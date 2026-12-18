"""
YouTube Publisher Service (YouTubeService)
===========================================
Lapisan Logika Bisnis untuk YouTube Studio Suite:
- Pengelolaan Google OAuth2 Token (Auth URL, Exchange Code, Auto-Refresh Token)
- Protokol Resumable Upload ke YouTube Data API v3
- Pengaturan Template Judul, Deskripsi, Tag, & Kategori
- Antrean, Riwayat Video Terunggah, dan Penjadwalan
"""

import io
import os
import re
import json
import time
import uuid
import zlib
import tempfile
import subprocess
import threading
import urllib.parse
from datetime import datetime, date, timedelta
from typing import List, Optional, Dict, Any, Set
from pathlib import Path
import requests
from sqlalchemy.orm import Session
from app.dal.youtube_dal import YouTubeDAL
from app.dal.video_dal import VideoDAL
from app.dal.schedule_dal import ScheduleDAL, ActivityLogDAL
from app.models.entities import YouTubeUpload, Schedule

VIDEO_EXTENSIONS = {".mp4", ".mov", ".mkv", ".webm", ".avi", ".ts", ".flv"}
THUMBNAIL_EXTENSIONS = (".jpg", ".jpeg", ".png", ".webp")
THUMBNAIL_UPLOAD_DIR = Path("uploads/thumbnails")
_SCHEDULER_RUN_LOCK = threading.Lock()

_DAY_KEY_TO_WEEKDAY = {
    "mon": 0, "1": 0,
    "tue": 1, "2": 1,
    "wed": 2, "3": 2,
    "thu": 3, "4": 3,
    "fri": 4, "5": 4,
    "sat": 5, "6": 5,
    "sun": 6, "0": 6, "7": 6,
}


def resolve_case_insensitive_posix(path_obj: Path) -> Optional[Path]:
    """Mencoba mencocokkan segmen path secara case-insensitive di Linux (misal /media/Youtube -> /media/youtube)."""
    parts = path_obj.parts
    if not parts or parts[0] != "/":
        return None
    current = Path("/")
    for part in parts[1:]:
        nxt = current / part
        if nxt.exists():
            current = nxt
            continue
        if not current.is_dir():
            return None
        match = next((p for p in current.iterdir() if p.name.lower() == part.lower()), None)
        if not match:
            return None
        current = match
    return current


def resolve_scheduler_path(raw_path: str, expect_dir: bool = True) -> Path:
    """
    Menyelesaikan path folder/file Linux & Windows termasuk path host Docker
    yang di-mount via SCHEDULER_HOST_DIR -> SCHEDULER_CONTAINER_DIR (/media/youtube)
    maupun HOST_FS_MOUNT (/host_fs).
    """
    clean = raw_path.strip().strip('"').strip("'")
    if not clean:
        raise ValueError("Path folder tidak boleh kosong.")

    candidate = Path(clean).expanduser()
    if candidate.exists() and (candidate.is_dir() if expect_dir else candidate.is_file()):
        return candidate

    ci_candidate = resolve_case_insensitive_posix(candidate)
    if ci_candidate and (ci_candidate.is_dir() if expect_dir else ci_candidate.is_file()):
        return ci_candidate

    host_dir = os.getenv("SCHEDULER_HOST_DIR", "").strip().replace("\\", "/").rstrip("/")
    container_dir = os.getenv("SCHEDULER_CONTAINER_DIR", "/media/youtube").strip() or "/media/youtube"
    clean_posix = clean.replace("\\", "/").rstrip("/")

    if host_dir and (clean_posix.lower() == host_dir.lower() or clean_posix.lower().startswith(host_dir.lower() + "/")):
        rel = clean_posix[len(host_dir):].lstrip("/")
        mapped = Path(container_dir) / rel if rel else Path(container_dir)
        if mapped.exists() and (mapped.is_dir() if expect_dir else mapped.is_file()):
            return mapped
        ci_mapped = resolve_case_insensitive_posix(mapped)
        if ci_mapped and (ci_mapped.is_dir() if expect_dir else ci_mapped.is_file()):
            return ci_mapped

    host_fs_root = Path(os.getenv("HOST_FS_MOUNT", "/host_fs"))
    if clean_posix.startswith("/") and host_fs_root.exists() and host_fs_root.is_dir():
        host_candidate = host_fs_root / clean_posix.lstrip("/")
        if host_candidate.exists() and (host_candidate.is_dir() if expect_dir else host_candidate.is_file()):
            return host_candidate
        ci_host = resolve_case_insensitive_posix(host_candidate)
        if ci_host and (ci_host.is_dir() if expect_dir else ci_host.is_file()):
            return ci_host

    if expect_dir:
        raise FileNotFoundError(
            f"Folder '{clean}' tidak ditemukan di dalam server/container. "
            f"Gunakan path container '{container_dir}' atau '/app/uploads' "
            "(atau sesuaikan volume mount di docker-compose.yml)."
        )
    raise FileNotFoundError(f"File tidak ditemukan: '{clean}'")

YOUTUBE_CATEGORIES: List[Dict[str, str]] = [
    {"id": "28", "label": "Sains & Teknologi (Science & Technology)"},
    {"id": "27", "label": "Pendidikan & Tutorial (Education)"},
    {"id": "22", "label": "Orang & Blog (People & Blogs)"},
    {"id": "24", "label": "Hiburan (Entertainment)"},
    {"id": "26", "label": "Panduan & Gaya Hidup (Howto & Style)"},
    {"id": "25", "label": "Berita & Politik (News & Politics)"},
    {"id": "20", "label": "Game & Gaming (Gaming)"},
    {"id": "10", "label": "Musik (Music)"},
    {"id": "23", "label": "Komedi (Comedy)"},
    {"id": "17", "label": "Olahraga (Sports)"},
    {"id": "1", "label": "Film & Animasi (Film & Animation)"},
    {"id": "19", "label": "Perjalanan & Acara (Travel & Events)"},
    {"id": "15", "label": "Hewan Peliharaan (Pets & Animals)"},
    {"id": "2", "label": "Otomotif & Kendaraan (Autos & Vehicles)"},
]

CATEGORY_DEFAULT_TAGS: Dict[str, str] = {
    "28": "sains, teknologi, tutorial, coding, programming, software, ai, otomatisasi, review teknologi, tips komputer, gadget, inovasi digital, tech indonesia, project you",
    "27": "edukasi, pendidikan, belajar, tutorial, cara membuat, materi pembelajaran, ilmu pengetahuan, tips belajar, kursus online, kuliah, pembahasan lengkap, penjelasan, project you",
    "22": "vlog, daily vlog, keseharian, podcast, diskusi, cerita, opini, sharing, konten kreator, aktivitas harian, kisah inspiratif, lifestyle, obrolan santai, project you",
    "24": "hiburan, entertainment, seruseruan, acara, highlights, viral, trending, obrolan seru, reaction, kompilasi, podcast hiburan, tontonan menarik, shorts",
    "26": "panduan, howto, tips dan trik, diy, tutorial praktis, step by step, cara mudah, life hacks, gaya hidup, rekomendasi, review produk, solusi praktis",
    "25": "berita, politik, diskusi publik, opini, analisis, isu terkini, kajian mendalam, wawasan kebangsaan, informasi terbaru, komentar, indonesia, sosial",
    "20": "gaming, gameplay, walkthrough, mabar, highlights game, esports, gamer indonesia, tips main game, review game, live stream clips, ranked, shorts gaming",
    "10": "musik, lagu, cover lagu, instrumental, audio santai, lofi, playlist musik, musisi indonesia, remix, soundscape, music video, hiburan musik",
    "23": "komedi, lucu, ngakak, humor, standup comedy, parodi, sketsa lucu, meme, hiburan komedi, reaction lucu, cerita lucu, shorts komedi",
    "17": "olahraga, sports, highlights pertandingan, fitness, workout, latihan fisik, kesehatan, sepakbola, bulutangkis, tips olahraga, motivasi olahraga",
    "1": "film, animasi, short movie, sinematik, review film, alur cerita, storytelling, editing video, videografi, karya kreatif, behind the scenes",
    "19": "travel, wisata, jalan jalan, vlog perjalanan, destinasi wisata, kuliner nusantara, petualangan, eksplorasi alam, review tempat, liburan keluarga",
    "15": "hewan peliharaan, kucing lucu, anjing, pecinta hewan, perawatan hewan, edukasi hewan, momen menggemaskan, video hewan, shorts hewan",
    "2": "otomotif, mobil, motor, review kendaraan, modifikasi, tips otomotif, perawatan mesin, test drive, touring motor, otomotif indonesia",
}

YOUTUBE_DEFAULT_NICHES: List[Dict[str, Any]] = [
    {
        "key": "shorts_spontan",
        "label": "Video Shorts & Klip Spontan",
        "youtube_category_id": "24",
        "tone": "spontan",
        "auto_shorts": True,
        "sample_channels": "Galeri Spontan Acak, Sukasuka",
        "tags": "shorts indonesia, galeri spontan, momen unik, klip viral, video singkat, hiburan cepat, trending shorts, daily clips",
        "is_custom": False,
    },
    {
        "key": "hiburan_lucu",
        "label": "Hiburan Lucu, Kocak & Komedi",
        "youtube_category_id": "23",
        "tone": "lucu",
        "auto_shorts": False,
        "sample_channels": "Sukasuka, Emon.S Group",
        "tags": "video lucu, hiburan ngakak, komedi indonesia, parodi, momen kocak, reaksi lucu, hiburan santai, shorts lucu, ngakak abis",
        "is_custom": False,
    },
    {
        "key": "horor_misteri",
        "label": "Horor, Mistis & Kisah Misteri",
        "youtube_category_id": "24",
        "tone": "horor",
        "auto_shorts": False,
        "sample_channels": "Misteri Receh, Ride Berbisik",
        "tags": "horor indonesia, cerita misteri, misteri receh, kisah nyata mistis, penampakan, penelusuran malam, cerita serem, horor terbaru, mitos",
        "is_custom": False,
    },
    {
        "key": "musik_misteri",
        "label": "Musik Misteri, Ambience & Audio Serem",
        "youtube_category_id": "10",
        "tone": "musik",
        "auto_shorts": False,
        "sample_channels": "Putar Music Misteri",
        "tags": "musik misteri, putar music misteri, instrumen horor, backsound serem, dark ambient, musik pengantar tidur misteri, audio horor, soundscape",
        "is_custom": False,
    },
    {
        "key": "cerita_nusantara",
        "label": "Cerita Nusantara, Sejarah & Legenda",
        "youtube_category_id": "27",
        "tone": "storytelling",
        "auto_shorts": False,
        "sample_channels": "Tales of Nusantara",
        "tags": "tales of nusantara, kisah nusantara, cerita rakyat, sejarah indonesia, legenda nusantara, dongeng daerah, budaya indonesia, misteri sejarah",
        "is_custom": False,
    },
    {
        "key": "touring_otomotif",
        "label": "Touring Motor, Motovlog & Otomotif",
        "youtube_category_id": "2",
        "tone": "touring",
        "auto_shorts": False,
        "sample_channels": "Ride Berbisik",
        "tags": "ride berbisik, touring motor, motovlog indonesia, sunmori, night ride, jalan santai, petualangan motor, otomotif indonesia, cerita jalanan",
        "is_custom": False,
    },
    {
        "key": "kuliner_makan",
        "label": "Kuliner, Mukbang & Wisata Makan",
        "youtube_category_id": "22",
        "tone": "kuliner",
        "auto_shorts": False,
        "sample_channels": "Medal Asih Jaya, Sukasuka",
        "tags": "kuliner indonesia, makan enak, wisata kuliner, mukbang, review makanan, jajanan viral, street food, kuliner nusantara, food vlog",
        "is_custom": False,
    },
    {
        "key": "diskusi_kritis",
        "label": "Diskusi Kritis, Podcast & Sains/Teknologi",
        "youtube_category_id": "28",
        "tone": "diskusi",
        "auto_shorts": False,
        "sample_channels": "Diskusi / Podcast / Teknologi",
        "tags": "diskusi kritis, podcast indonesia, opini, bedah isu, sains, teknologi, edukasi, pemikiran kritis, analisis publik, project you",
        "is_custom": False,
    },
]

DEFAULT_SETTINGS = {
    'default_title_format': '{filename}',
    'default_description': (
        "🎬 PROJECT YOU - KONTEN & MEDIA\n"
        "Tanggal: {date}\n"
        "File: {filename}\n\n"
        "📌 VIDEO HIGHLIGHTS:\n"
        "- Konten rekaman video studio dan otomatisasi rumah\n"
        "- Diproduksi dengan Project YOU\n\n"
        "🚀 Project YOU Media & Automation Hub"
    ),
    'default_tags': CATEGORY_DEFAULT_TAGS['28'],
    'default_privacy': 'unlisted',
    'default_category': '28', # 28 = Science & Technology
    'default_niche': 'diskusi_kritis',
    'custom_niches': '[]',
    'ai_title_mode': 'hybrid', # off | local | gemini | hybrid
    'gemini_api_key': '',
    'gemini_model': 'gemini-2.5-flash-lite',
    'default_thumbnail_mode': 'auto_frame', # auto_frame | custom_default | none
    'default_thumbnail_path': '',
    'client_id': '',
    'client_secret': '',
    'refresh_token': '',
    'access_token': '',
    'token_expiry': '0',
    'auto_refresh_enabled': '1',
    'last_refresh_at': '',
    'last_refresh_error': '',
    'scheduler_enabled': '0',
    'scheduler_folder': '',
    'scheduler_interval_minutes': '30',
    'scheduler_mode': 'asap',
    'scheduler_frequency': '1',
    'scheduler_time_1': '17:00',
    'scheduler_time_2': '12:00',
    'scheduler_upload_times': '09:00,17:00',
    'scheduler_daily_limit': '2',
    'scheduler_active_days': 'Mon,Tue,Wed,Thu,Fri',
    'scheduler_timezone_offset': '7',
    'scheduler_privacy': 'public',
    'scheduler_thumbnail_mode': 'auto_frame',
    'scheduler_last_run_at': '',
    'scheduler_last_upload_at': '',
    'scheduler_last_status': 'idle',
    'scheduler_last_message': '',
    'scheduler_last_slot_date': '',
    'scheduler_last_slot_times': '',
    'scheduler_owner_id': '',
    'scheduler_auto_delete_days': '7',
    'scheduler_last_cleanup_at': '',
    'scheduler_deleted_count': '0'
}

class YouTubeService:
    def __init__(self, db: Session):
        self.db = db
        self.yt_dal = YouTubeDAL(db)
        self.video_dal = VideoDAL(db)
        self.ensure_default_settings()

    def ensure_default_settings(self) -> None:
        """Memastikan konfigurasi default ada di database."""
        current = self.yt_dal.get_all_settings()
        to_add = {}
        for k, v in DEFAULT_SETTINGS.items():
            if k not in current:
                to_add[k] = v
        if to_add:
            self.yt_dal.set_settings(to_add)

    # =====================================================================
    # PENGATURAN (SETTINGS)
    # =====================================================================

    def get_settings(self, mask_secret: bool = True) -> Dict[str, str]:
        """Mengambil seluruh data pengaturan YouTube."""
        settings = self.yt_dal.get_all_settings()
        # Gabungkan dengan default jika ada yang kurang
        merged = {**DEFAULT_SETTINGS, **settings}
        if mask_secret:
            if merged.get('access_token'):
                merged['access_token'] = '***'
            if merged.get('gemini_api_key'):
                merged['gemini_api_key'] = '***'
        return merged

    def save_settings(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Menyimpan data pengaturan YouTube serta menyinkronkan status scheduler."""
        # Jangan simpan masking '***', rapikan spasi kredensial OAuth
        filtered: Dict[str, Any] = {}
        cred_updated = False
        scheduler_updated = False
        for k, v in data.items():
            if k in ('access_token', 'gemini_api_key') and v == '***':
                continue
            if k in ('client_id', 'client_secret', 'refresh_token', 'gemini_api_key', 'gemini_model') and isinstance(v, str):
                filtered[k] = v.strip()
                if k in ('client_id', 'client_secret', 'refresh_token'):
                    cred_updated = True
            else:
                filtered[k] = v
            if k.startswith('scheduler_'):
                scheduler_updated = True

        # Validasi batas maksimal konfigurasi scheduler (maks. 10x/hari & maks. 10 jam upload)
        if 'scheduler_upload_times' in filtered:
            cleaned_times = self._normalize_upload_times_list(filtered['scheduler_upload_times'])
            filtered['scheduler_upload_times'] = ','.join(cleaned_times)
            filtered['scheduler_last_slot_times'] = ''

        if 'scheduler_daily_limit' in filtered:
            filtered['scheduler_daily_limit'] = self._normalize_daily_limit_str(filtered['scheduler_daily_limit'])

        if 'scheduler_interval_minutes' in filtered:
            try:
                iv = max(1, min(1440, int(filtered['scheduler_interval_minutes'])))
                filtered['scheduler_interval_minutes'] = str(iv)
            except (TypeError, ValueError):
                filtered['scheduler_interval_minutes'] = '30'

        if 'scheduler_auto_delete_days' in filtered:
            try:
                ret_days = max(0, min(365, int(filtered['scheduler_auto_delete_days'])))
                filtered['scheduler_auto_delete_days'] = str(ret_days)
            except (TypeError, ValueError):
                filtered['scheduler_auto_delete_days'] = '7'

        for pkey in ('scheduler_privacy', 'default_privacy'):
            if pkey in filtered:
                pval = str(filtered[pkey] or '').strip().lower()
                filtered[pkey] = pval if pval in ('public', 'unlisted', 'private') else 'public'

        for tkey in ('default_thumbnail_mode', 'scheduler_thumbnail_mode'):
            if tkey in filtered:
                tval = str(filtered[tkey] or '').strip().lower()
                filtered[tkey] = tval if tval in ('auto_frame', 'custom_default', 'none') else 'auto_frame'

        if 'ai_title_mode' in filtered:
            aval = str(filtered['ai_title_mode'] or '').strip().lower()
            filtered['ai_title_mode'] = aval if aval in ('off', 'local', 'gemini', 'hybrid') else 'hybrid'

        if cred_updated:
            filtered['last_refresh_error'] = ''

        self.yt_dal.set_settings(filtered)

        if scheduler_updated:
            merged = self.get_settings(mask_secret=True)
            local_now = self._get_local_now(merged)
            if merged.get('scheduler_enabled', '0') == '1':
                next_info = self._compute_next_schedule_info(merged, local_now)
                self.yt_dal.set_settings({
                    'scheduler_last_status': 'waiting_schedule',
                    'scheduler_last_message': f"Pengaturan diperbarui: {next_info} (Kuota: {merged.get('scheduler_daily_limit', 'unlimited')}/hari)."
                })
            else:
                self.yt_dal.set_settings({
                    'scheduler_last_status': 'idle',
                    'scheduler_last_message': 'Pengaturan scheduler disimpan (status nonaktif).'
                })

        return {"success": True, "message": "Pengaturan YouTube berhasil disimpan!"}

    def reset_template_defaults(self, category_id: Optional[str] = None) -> Dict[str, Any]:
        """Mengembalikan format judul, deskripsi (tanpa link eksternal Clipper), dan tags ke default kategori."""
        cat = str(category_id or DEFAULT_SETTINGS['default_category']).strip()
        if cat not in CATEGORY_DEFAULT_TAGS:
            cat = DEFAULT_SETTINGS['default_category']

        updates = {
            'default_title_format': DEFAULT_SETTINGS['default_title_format'],
            'default_description': DEFAULT_SETTINGS['default_description'],
            'default_category': cat,
            'default_tags': CATEGORY_DEFAULT_TAGS[cat],
            'default_privacy': DEFAULT_SETTINGS['default_privacy'],
        }
        self.yt_dal.set_settings(updates)
        return {
            "success": True,
            "message": f"Template default berhasil direset sesuai kategori ({cat}) tanpa link eksternal.",
            "settings": self.get_settings(mask_secret=True),
        }

    # =====================================================================
    # NICHE / TEMA KONTEN & HYBRID AI TITLE GENERATOR (GEMINI + SMART LOKAL)
    # =====================================================================

    def _get_custom_niches(self) -> List[Dict[str, Any]]:
        raw = self.yt_dal.get_setting('custom_niches') or '[]'
        try:
            items = json.loads(raw)
            if isinstance(items, list):
                return [item for item in items if isinstance(item, dict) and item.get('key')]
        except Exception:
            pass
        return []

    def list_all_niches(self) -> List[Dict[str, Any]]:
        """Menggabungkan daftar tema/niche bawaan + tema custom user."""
        customs = self._get_custom_niches()
        merged: Dict[str, Dict[str, Any]] = {}
        for item in YOUTUBE_DEFAULT_NICHES:
            merged[item["key"]] = {**item, "is_custom": False}
        for item in customs:
            k = str(item["key"]).strip().lower()
            merged[k] = {
                "key": k,
                "label": str(item.get("label") or k).strip(),
                "youtube_category_id": str(item.get("youtube_category_id") or "24").strip(),
                "tone": str(item.get("tone") or "spontan").strip().lower(),
                "auto_shorts": bool(item.get("auto_shorts", False)),
                "sample_channels": str(item.get("sample_channels") or "Custom Channel").strip(),
                "tags": str(item.get("tags") or CATEGORY_DEFAULT_TAGS.get(str(item.get("youtube_category_id") or "24"), "")).strip(),
                "is_custom": True,
            }
        return list(merged.values())

    def save_custom_niche(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Menambahkan atau memperbarui kategori/tema konten custom user."""
        label = str(data.get("label") or "").strip()
        if not label:
            raise ValueError("Nama tema/kategori wajib diisi!")
        raw_key = str(data.get("key") or re.sub(r'[^a-z0-9]+', '_', label.lower())).strip('_')
        if not raw_key:
            raw_key = f"custom_{uuid.uuid4().hex[:6]}"
        cat_id = str(data.get("youtube_category_id") or "24").strip()
        if cat_id not in CATEGORY_DEFAULT_TAGS:
            cat_id = "24"
        item = {
            "key": raw_key,
            "label": label,
            "youtube_category_id": cat_id,
            "tone": str(data.get("tone") or "diskusi").strip().lower(),
            "auto_shorts": bool(data.get("auto_shorts", False)),
            "sample_channels": str(data.get("sample_channels") or "Custom Channel").strip(),
            "tags": str(data.get("tags") or CATEGORY_DEFAULT_TAGS.get(cat_id, "")).strip(),
            "is_custom": True,
        }
        customs = [c for c in self._get_custom_niches() if str(c.get("key")).strip().lower() != raw_key]
        customs.append(item)
        self.yt_dal.set_settings({"custom_niches": json.dumps(customs)})
        return {"success": True, "niche": item, "niches": self.list_all_niches()}

    def delete_custom_niche(self, key: str) -> Dict[str, Any]:
        clean_k = (key or "").strip().lower()
        customs = self._get_custom_niches()
        new_customs = [c for c in customs if str(c.get("key")).strip().lower() != clean_k]
        if len(new_customs) == len(customs):
            raise ValueError("Tema custom tidak ditemukan atau termasuk tema bawaan sistem.")
        self.yt_dal.set_settings({"custom_niches": json.dumps(new_customs)})
        return {"success": True, "niches": self.list_all_niches()}

    def _resolve_niche(self, niche_key: Optional[str], category_id: Optional[str]) -> Dict[str, Any]:
        niches = self.list_all_niches()
        if niche_key:
            found = next((n for n in niches if n["key"] == niche_key.strip().lower()), None)
            if found:
                return found
        if category_id:
            found = next((n for n in niches if n["youtube_category_id"] == str(category_id).strip()), None)
            if found:
                return found
        return niches[0]

    def _probe_is_youtube_short(self, file_path: Optional[str]) -> bool:
        """Memeriksa lewat ffprobe apakah video berdurasi <= 61 detik atau rasio portrait (Shorts)."""
        if not file_path or not os.path.exists(file_path):
            return False
        try:
            cmd = [
                "ffprobe", "-v", "error", "-select_streams", "v:0",
                "-show_entries", "stream=width,height", "-show_entries", "format=duration",
                "-of", "json", file_path
            ]
            proc = subprocess.run(cmd, capture_output=True, text=True, timeout=6)
            if proc.returncode != 0 or not proc.stdout:
                return False
            info = json.loads(proc.stdout)
            dur = float((info.get("format") or {}).get("duration") or 0)
            streams = info.get("streams") or []
            w = int(streams[0].get("width") or 0) if streams else 0
            h = int(streams[0].get("height") or 0) if streams else 0
            if dur > 0 and dur <= 61.0:
                return True
            if h > w > 0 and dur <= 90.0:
                return True
        except Exception:
            pass
        return False

    def _fit_yt_title(self, text: str, is_short: bool = False) -> str:
        clean = re.sub(r'\s+', ' ', (text or '')).strip()
        if is_short and "#shorts" not in clean.lower():
            if len(clean) + 8 <= 98:
                clean = f"{clean} #Shorts"
        if len(clean) > 98:
            clean = clean[:95].rstrip(" ,:-|") + "..."
        return clean

    def _generate_local_smart_metadata(
        self,
        raw_filename: str,
        niche_obj: Dict[str, Any],
        is_short: bool
    ) -> Dict[str, str]:
        """Meracik judul YouTube menarik, deskripsi & tag berbasis rule cerdas (gratis, 0 kuota API)."""
        stem = Path(raw_filename).stem if "." in raw_filename else raw_filename
        parts = [p.strip(" -_") for p in re.split(r'_+|\s+-\s+|\|', stem) if p.strip(" -_")]
        clean_topic = re.sub(r'[-_]+', ' ', " — ".join(parts) if parts else stem).strip()
        clean_topic = re.sub(r'\s+', ' ', clean_topic).strip() or "Video Terbaru"
        first_word = clean_topic.split()[0].lower().strip(",.?!") if clean_topic else ""

        tone = (niche_obj.get("tone") or "diskusi").lower()
        seed_idx = zlib.crc32(clean_topic.encode("utf-8"))
        today_str = date.today().isoformat()

        is_question = first_word in ("bolehkah", "kenapa", "mengapa", "apakah", "bagaimana", "siapa", "kapan", "apa", "kok")
        if is_question:
            q_base = clean_topic.rstrip("?!.") + "?"
            q_patterns = [
                f"{q_base} Ini Fakta Mengejutkannya!",
                f"{q_base} Mari Bedah Tuntas!",
                f"Banyak yang Belum Tahu: {q_base}",
            ]
            title_raw = q_patterns[seed_idx % len(q_patterns)]
        else:
            hook_bank = {
                "horor": [
                    "Merinding! {t} — Kisah Misteri Nyata",
                    "Jangan Tonton Sendirian! {t} | Horor",
                    "Fakta Mistis di Balik {t}",
                    "Terungkap! Misteri {t} yang Bikin Bulu Kuduk Berdiri",
                ],
                "musik": [
                    "Audio Misteri: {t} | Backsound Horor & Ambience",
                    "Suasana Mencekam: {t} — Musik Misteri",
                    "Putar Malam Hari? {t} | Dark Ambient",
                ],
                "lucu": [
                    "Auto Ngakak! {t} Bikin Geleng-Geleng 😂",
                    "Momen Kocak: {t} | Hiburan Santai",
                    "Reaksi Tak Terduga Saat {t}!",
                ],
                "touring": [
                    "Gas Tipis-Tipis! {t} | Motovlog Touring",
                    "Cerita di Jalan: {t} | Ride Santai",
                    "Eksplor Jalur {t} — Penuh Kejutan di Jalan!",
                ],
                "kuliner": [
                    "Nikmat & Nagih! Review Jujur {t} | Kuliner",
                    "Cobain {t}! Rasanya Di Luar Dugaan 😋",
                    "Hidden Gem Kuliner: {t} Wajib Coba!",
                ],
                "storytelling": [
                    "Kisah Nusantara: {t} yang Jarang Diketahui",
                    "Legenda & Sejarah: {t} | Cerita Rakyat",
                    "Mengungkap Jejak {t} di Nusantara",
                ],
                "spontan": [
                    "Momen Spontan! {t}",
                    "Terekam Kamera! {t}",
                    "Seketika Viral? {t}",
                ],
                "diskusi": [
                    "Bedah Tuntas: {t} | Diskusi Kritis",
                    "Sisi Lain {t} yang Jarang Dibahas",
                    "Fakta & Perspektif Baru Tentang {t}",
                ],
            }
            choices = hook_bank.get(tone, hook_bank["diskusi"])
            title_raw = choices[seed_idx % len(choices)].replace("{t}", clean_topic)

        final_title = self._fit_yt_title(title_raw, is_short=is_short or bool(niche_obj.get("auto_shorts")))
        niche_label = niche_obj.get("label") or "Konten YouTube"
        niche_tags = niche_obj.get("tags") or CATEGORY_DEFAULT_TAGS.get(niche_obj.get("youtube_category_id", "28"), "")
        extra_kw = ", ".join([w.lower() for w in re.findall(r'[A-Za-z0-9]{4,}', clean_topic)[:5]])
        combined_tags = ", ".join(dict.fromkeys([t.strip() for t in f"{extra_kw}, {niche_tags}".split(",") if t.strip()]))

        desc = (
            f"🎬 {final_title}\n"
            f"Kategori / Tema: {niche_label}\n"
            f"Tanggal Publikasi: {today_str}\n\n"
            f"📌 RINGKASAN:\n"
            f"- Membahas seputar: {clean_topic}\n"
            f"- Jangan lupa Like, Komen, & Subscribe untuk update video terbaru!\n\n"
            f"#ProjectYOU #{tone}" + (" #Shorts" if is_short else "")
        )
        return {
            "title": final_title,
            "description": desc,
            "tags": combined_tags,
            "source": "local",
        }

    def _generate_gemini_metadata(
        self,
        raw_filename: str,
        niche_obj: Dict[str, Any],
        is_short: bool,
        api_key: str,
        model: str
    ) -> Dict[str, str]:
        """Memanggil Gemini API REST untuk membuat judul klik-layak, deskripsi, dan tags."""
        clean_name = Path(raw_filename).stem if "." in raw_filename else raw_filename
        clean_name = re.sub(r'[-_]+', ' ', clean_name).strip()
        tone = niche_obj.get("label") or niche_obj.get("tone") or "Umum"
        cat_id = niche_obj.get("youtube_category_id") or "24"
        sample_ch = niche_obj.get("sample_channels") or ""

        prompt = (
            "Kamu adalah ahli strategi YouTube Indonesia profesional.\n"
            f"Berdasarkan topik/nama file video: \"{clean_name}\"\n"
            f"Tema/Niche Channel: \"{tone}\" (YouTube Category ID: {cat_id}, referensi nuansa channel: {sample_ch}).\n"
            f"Video Shorts: {'Ya (maks 60 detik, tambahkan #Shorts)' if is_short else 'Tidak'}.\n\n"
            "Tugas:\n"
            "1. Buat 1 judul YouTube bahasa Indonesia yang sangat menarik, memancing rasa penasaran (hook kuat), natural (tidak terasa kaku/robot), tanpa clickbait bohong, panjang 45-85 karakter (maksimal 95 karakter).\n"
            "2. Buat deskripsi singkat yang rapi (2-4 baris + hashtag relevan, TANPA link promosi eksternal situs pihak ketiga).\n"
            "3. Buat 10-14 tags dipisahkan tanda koma yang relevan dengan topik dan temanya.\n\n"
            'Kembalikan HANYA JSON murni dengan kunci persis: {"title": "...", "description": "...", "tags": "..."}'
        )

        url = f"https://generativelanguage.googleapis.com/v1beta/models/{urllib.parse.quote(model)}:generateContent?key={urllib.parse.quote(api_key)}"
        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {
                "temperature": 0.85,
                "maxOutputTokens": 512,
                "responseMimeType": "application/json",
            },
        }
        resp = requests.post(url, json=payload, timeout=20)
        if not resp.ok:
            raise ValueError(f"Gemini API error ({resp.status_code}): {resp.text[:220]}")

        body = resp.json()
        candidates = body.get("candidates") or []
        parts = ((candidates[0].get("content") or {}).get("parts") or []) if candidates else []
        raw_text = "".join(p.get("text", "") for p in parts if isinstance(p, dict)).strip()
        # Bersihkan blok markdown ```json jika tetap muncul
        raw_text = re.sub(r'^```(?:json)?\s*|\s*```$', '', raw_text, flags=re.IGNORECASE).strip()
        parsed = json.loads(raw_text)

        title = self._fit_yt_title(str(parsed.get("title") or clean_name), is_short=is_short)
        description = str(parsed.get("description") or "").strip()
        tags = str(parsed.get("tags") or "").strip()
        if not title:
            raise ValueError("Gemini mengembalikan judul kosong.")
        return {
            "title": title,
            "description": description,
            "tags": tags,
            "source": "gemini",
            "model": model,
        }

    def generate_smart_metadata(
        self,
        raw_filename: str,
        category_id: Optional[str] = None,
        niche_key: Optional[str] = None,
        ai_mode: Optional[str] = None,
        file_path: Optional[str] = None
    ) -> Dict[str, Any]:
        """Menghasilkan judul menarik + deskripsi + tags secara hybrid (Gemini LLM -> Fallback Lokal)."""
        settings = self.yt_dal.get_all_settings()
        eff_niche_key = niche_key or settings.get("default_niche")
        eff_cat = category_id or settings.get("default_category")
        niche_obj = self._resolve_niche(eff_niche_key, eff_cat)
        is_short = bool(niche_obj.get("auto_shorts")) or self._probe_is_youtube_short(file_path)

        eff_mode = (ai_mode or settings.get("ai_title_mode") or "hybrid").strip().lower()
        api_key = (settings.get("gemini_api_key") or "").strip()
        model = (settings.get("gemini_model") or "gemini-2.5-flash-lite").strip() or "gemini-2.5-flash-lite"

        ai_warning: Optional[str] = None
        if eff_mode in ("gemini", "hybrid"):
            if api_key:
                try:
                    gem = self._generate_gemini_metadata(raw_filename, niche_obj, is_short, api_key, model)
                    return {**gem, "niche": niche_obj["key"], "category": niche_obj["youtube_category_id"], "is_short": is_short}
                except Exception as exc:
                    ai_warning = str(exc)
            elif eff_mode == "gemini":
                ai_warning = "Gemini API Key belum diisi di Pengaturan; menggunakan Smart Rule Lokal."

        local = self._generate_local_smart_metadata(raw_filename, niche_obj, is_short=is_short)
        if ai_warning:
            local["source"] = "local_fallback"
            local["ai_warning"] = ai_warning
        return {**local, "niche": niche_obj["key"], "category": niche_obj["youtube_category_id"], "is_short": is_short}

    def _parse_oauth_error(self, res: requests.Response) -> str:
        """Memformat pesan error Google OAuth2 agar mudah dipahami."""
        try:
            err_json = res.json()
            err_code = err_json.get('error', '')
            err_desc = err_json.get('error_description', '') or res.text
        except Exception:
            err_code = ''
            err_desc = res.text

        if err_code == 'invalid_grant':
            return (
                f"Refresh Token ditolak/kedaluwarsa ({err_desc}). "
                "Pastikan OAuth Consent Screen di Google Cloud sudah di-Publish (In Production) "
                "agar token tidak hangus setiap 7 hari, lalu ambil Refresh Token baru."
            )
        return f"{err_code}: {err_desc}".strip(': ')

    # =====================================================================
    # GOOGLE OAUTH2 FLOW
    # =====================================================================

    def get_auth_url(self, redirect_uri: str = "urn:ietf:wg:oauth:2.0:oob") -> Dict[str, str]:
        """Menghasilkan URL login persetujuan Google OAuth2."""
        settings = self.yt_dal.get_all_settings()
        client_id = settings.get('client_id', '').strip()
        if not client_id:
            raise ValueError("Client ID Google OAuth belum dikonfigurasi di tab Pengaturan!")

        params = {
            'client_id': client_id,
            'redirect_uri': redirect_uri,
            'response_type': 'code',
            'scope': 'https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube',
            'access_type': 'offline',
            'prompt': 'consent'
        }
        auth_url = f"https://accounts.google.com/o/oauth2/v2/auth?{urllib.parse.urlencode(params)}"
        return {"auth_url": auth_url}

    def exchange_code(self, code: str, redirect_uri: str = "urn:ietf:wg:oauth:2.0:oob") -> Dict[str, Any]:
        """Menukar Authorization Code menjadi Access Token & Refresh Token."""
        settings = self.yt_dal.get_all_settings()
        client_id = settings.get('client_id', '').strip()
        client_secret = settings.get('client_secret', '').strip()

        if not client_id or not client_secret:
            raise ValueError("Client ID & Client Secret wajib diisi terlebih dahulu!")

        token_url = "https://oauth2.googleapis.com/token"
        payload = {
            'code': code.strip(),
            'client_id': client_id,
            'client_secret': client_secret,
            'redirect_uri': redirect_uri,
            'grant_type': 'authorization_code'
        }
        res = requests.post(token_url, data=payload, timeout=15)
        if not res.ok:
            raise ValueError(f"Gagal menukar token: {self._parse_oauth_error(res)}")

        data = res.json()
        now_ms = int(time.time() * 1000)
        expires_in = int(data.get('expires_in', 3600))
        new_expiry = now_ms + (expires_in * 1000)

        updates = {
            'access_token': data.get('access_token', ''),
            'token_expiry': str(new_expiry),
            'last_refresh_at': datetime.utcnow().isoformat() + 'Z',
            'last_refresh_error': ''
        }
        if data.get('refresh_token'):
            updates['refresh_token'] = data.get('refresh_token').strip()

        self.yt_dal.set_settings(updates)
        return {
            "success": True,
            "has_refresh_token": bool(data.get('refresh_token')),
            "access_token": data.get('access_token'),
            "token_expiry": new_expiry,
            "last_refresh_at": updates['last_refresh_at']
        }

    def _request_token_with_refresh(self, client_id: str, client_secret: str, refresh_token: str) -> Dict[str, Any]:
        """Menukar refresh_token ke access_token baru melalui endpoint Google OAuth."""
        token_url = "https://oauth2.googleapis.com/token"
        payload = {
            'client_id': client_id,
            'client_secret': client_secret,
            'refresh_token': refresh_token,
            'grant_type': 'refresh_token'
        }
        res = requests.post(token_url, data=payload, timeout=15)
        if not res.ok:
            err_msg = self._parse_oauth_error(res)
            raise ValueError(err_msg)

        data = res.json()
        new_token = data.get('access_token')
        if not new_token:
            raise ValueError("Google OAuth tidak mengembalikan access_token baru.")
        return data

    def refresh_access_token(self, force: bool = False) -> Dict[str, Any]:
        """Memperbarui Access Token Google secara otomatis menggunakan Refresh Token."""
        settings = self.yt_dal.get_all_settings()
        client_id = settings.get('client_id', '').strip()
        client_secret = settings.get('client_secret', '').strip()
        refresh_token = settings.get('refresh_token', '').strip()
        access_token = settings.get('access_token', '').strip()
        expiry = int(settings.get('token_expiry', 0) or 0)
        now_ms = int(time.time() * 1000)

        # Jika masih valid (> 5 menit sebelum kedaluwarsa) dan tidak force refresh
        if not force and access_token and now_ms < (expiry - 300000):
            return {
                "access_token": access_token,
                "token_expiry": expiry,
                "last_refresh_at": settings.get('last_refresh_at', ''),
                "refreshed": False
            }

        if not client_id or not client_secret or not refresh_token:
            return {
                "access_token": access_token,
                "token_expiry": expiry,
                "last_refresh_at": settings.get('last_refresh_at', ''),
                "refreshed": False,
                "warning": "Client ID, Secret, atau Refresh Token belum dikonfigurasi lengkap."
            }

        try:
            data = self._request_token_with_refresh(client_id, client_secret, refresh_token)
        except ValueError as exc:
            err_msg = str(exc)
            self.yt_dal.set_settings({'last_refresh_error': err_msg})
            raise ValueError(f"Gagal refresh token Google: {err_msg}")

        new_token = data['access_token']
        expires_in = int(data.get('expires_in', 3600))
        new_expiry = now_ms + (expires_in * 1000)
        refreshed_at = datetime.utcnow().isoformat() + 'Z'

        updates = {
            'access_token': new_token,
            'token_expiry': str(new_expiry),
            'last_refresh_at': refreshed_at,
            'last_refresh_error': ''
        }
        # Jika Google melakukan rotasi refresh_token, simpan yang terbaru
        if data.get('refresh_token'):
            updates['refresh_token'] = data.get('refresh_token').strip()

        self.yt_dal.set_settings(updates)

        return {
            "access_token": new_token,
            "token_expiry": new_expiry,
            "last_refresh_at": refreshed_at,
            "refreshed": True
        }

    def auto_refresh_if_needed(self, buffer_ms: int = 600000) -> Dict[str, Any]:
        """
        Dipanggil oleh background worker:
        Memperbarui access_token secara otomatis jika auto_refresh_enabled aktif
        dan token belum ada atau mendekati masa kedaluwarsa (default 10 menit sebelum habis).
        """
        settings = self.yt_dal.get_all_settings()
        if settings.get('auto_refresh_enabled', '1') == '0':
            return {"skipped": True, "reason": "disabled"}

        client_id = settings.get('client_id', '').strip()
        client_secret = settings.get('client_secret', '').strip()
        refresh_token = settings.get('refresh_token', '').strip()
        if not client_id or not client_secret or not refresh_token:
            return {"skipped": True, "reason": "unconfigured"}

        access_token = settings.get('access_token', '').strip()
        expiry = int(settings.get('token_expiry', 0) or 0)
        now_ms = int(time.time() * 1000)

        if not access_token or now_ms >= (expiry - buffer_ms):
            return self.refresh_access_token(force=True)

        return {
            "skipped": True,
            "reason": "still_valid",
            "token_expiry": expiry
        }

    # =====================================================================
    # THUMBNAIL ENGINE & YOUTUBE UPLOAD (RESUMABLE PROTOCOL)
    # =====================================================================

    def _obtain_oauth_token(
        self,
        settings: Dict[str, str],
        oauth_override: Optional[Dict[str, str]] = None,
        force_refresh: bool = False
    ) -> str:
        """Mengambil access_token aktif (mendukung refresh_token khusus profil scheduler)."""
        oauth_override = oauth_override or {}
        custom_refresh = (oauth_override.get('refresh_token') or '').strip()
        if custom_refresh:
            cid = (oauth_override.get('client_id') or settings.get('client_id', '')).strip()
            csec = (oauth_override.get('client_secret') or settings.get('client_secret', '')).strip()
            if not cid or not csec:
                raise ValueError("Client ID & Client Secret Google OAuth belum diisi di Pengaturan.")
            tok_data = self._request_token_with_refresh(cid, csec, custom_refresh)
            return tok_data.get('access_token', '')

        info = self.refresh_access_token(force=force_refresh)
        tok = info.get('access_token', '')
        if not tok:
            raise ValueError(info.get('warning') or "Token Google OAuth tidak tersedia. Konfigurasi kredensial di tab Pengaturan.")
        return tok

    def _prepare_thumbnail_jpeg(self, image_path: str) -> bytes:
        """Mengonversi gambar thumbnail ke JPEG <= 1280x720 dan ukuran < 2MB sesuai syarat YouTube."""
        from PIL import Image

        with Image.open(image_path) as img:
            if img.mode in ("RGBA", "P", "LA"):
                bg = Image.new("RGB", img.size, (15, 23, 42))
                rgba = img.convert("RGBA")
                bg.paste(rgba, mask=rgba.split()[-1])
                img = bg
            elif img.mode != "RGB":
                img = img.convert("RGB")

            if img.width > 1280 or img.height > 720:
                img.thumbnail((1280, 720), Image.Resampling.LANCZOS)

            for q in (92, 85, 76, 65):
                buf = io.BytesIO()
                img.save(buf, format="JPEG", quality=q, optimize=True)
                raw = buf.getvalue()
                if len(raw) <= 1_950_000:
                    return raw
            return raw

    def _extract_auto_frame_thumbnail(self, video_path: str) -> Optional[bytes]:
        """Mengekstrak 1 frame jernih dari video memakai ffmpeg untuk dijadikan thumbnail otomatis."""
        tmp_fd, tmp_jpg = tempfile.mkstemp(suffix=".jpg", prefix="yt_thumb_")
        os.close(tmp_fd)
        try:
            for seek_sec in ("3", "0.5", "0"):
                cmd = [
                    "ffmpeg", "-y", "-ss", seek_sec, "-i", video_path,
                    "-frames:v", "1", "-q:v", "2", "-vf", "scale='min(1280,iw)':-2", tmp_jpg
                ]
                proc = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=30)
                if proc.returncode == 0 and os.path.exists(tmp_jpg) and os.path.getsize(tmp_jpg) > 512:
                    return self._prepare_thumbnail_jpeg(tmp_jpg)
            return None
        except Exception:
            return None
        finally:
            if os.path.exists(tmp_jpg):
                try:
                    os.remove(tmp_jpg)
                except Exception:
                    pass

    def _find_sidecar_thumbnail(self, video_path: str) -> Optional[str]:
        """Mencari file gambar pendamping (misal video.jpg / video.png) di folder video yang sama."""
        vp = Path(video_path)
        parent = vp.parent
        if not parent.exists() or not parent.is_dir():
            return None
        stem_lower = vp.stem.lower()
        for ext in THUMBNAIL_EXTENSIONS:
            direct = vp.with_suffix(ext)
            if direct.is_file():
                return str(direct)
        for entry in parent.iterdir():
            if entry.is_file() and entry.stem.lower() == stem_lower and entry.suffix.lower() in THUMBNAIL_EXTENSIONS:
                return str(entry)
        return None

    def set_video_thumbnail(
        self,
        youtube_id: str,
        image_bytes: bytes,
        oauth_override: Optional[Dict[str, str]] = None,
        mime_type: str = "image/jpeg"
    ) -> Dict[str, Any]:
        """Mengunggah thumbnail custom ke YouTube Data API v3 (`thumbnails.set`)."""
        if not youtube_id:
            raise ValueError("YouTube Video ID tidak ditemukan untuk set thumbnail.")
        settings = self.yt_dal.get_all_settings()
        token = self._obtain_oauth_token(settings, oauth_override=oauth_override, force_refresh=False)

        thumb_url = f"https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId={urllib.parse.quote(youtube_id)}&uploadType=media"
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": mime_type,
            "Content-Length": str(len(image_bytes)),
        }
        resp = requests.post(thumb_url, data=image_bytes, headers=headers, timeout=60)
        if resp.status_code == 401:
            token = self._obtain_oauth_token(settings, oauth_override=oauth_override, force_refresh=True)
            headers["Authorization"] = f"Bearer {token}"
            resp = requests.post(thumb_url, data=image_bytes, headers=headers, timeout=60)

        if not resp.ok:
            detail = resp.text
            if resp.status_code == 403:
                detail = (
                    "Channel YouTube belum verifikasi nomor HP (Custom Thumbnails disabled di YouTube Studio) "
                    f"atau izin ditolak: {resp.text}"
                )
            raise ValueError(f"Gagal set thumbnail YouTube ({resp.status_code}): {detail}")

        data = resp.json() if resp.content else {}
        items = data.get("items") or []
        thumbs = items[0] if items and isinstance(items[0], dict) else {}
        best_url = (
            (thumbs.get("maxres") or {}).get("url")
            or (thumbs.get("high") or {}).get("url")
            or (thumbs.get("medium") or {}).get("url")
            or f"https://i.ytimg.com/vi/{youtube_id}/hqdefault.jpg"
        )
        return {"success": True, "thumbnail_url": best_url}

    def upload_thumbnail_from_file(
        self,
        youtube_id: str,
        image_path: str,
        oauth_override: Optional[Dict[str, str]] = None
    ) -> Dict[str, Any]:
        """Menyiapkan gambar lokal menjadi JPEG valid lalu menguploadnya sebagai thumbnail video YouTube."""
        jpeg_bytes = self._prepare_thumbnail_jpeg(image_path)
        return self.set_video_thumbnail(youtube_id, jpeg_bytes, oauth_override=oauth_override, mime_type="image/jpeg")

    def save_default_thumbnail(self, temp_image_path: str) -> Dict[str, Any]:
        """Menyimpan gambar thumbnail default (tersedia untuk Upload Studio & Scheduler)."""
        THUMBNAIL_UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
        dest = THUMBNAIL_UPLOAD_DIR / "default_thumbnail.jpg"
        jpeg_bytes = self._prepare_thumbnail_jpeg(temp_image_path)
        dest.write_bytes(jpeg_bytes)
        self.yt_dal.set_settings({"default_thumbnail_path": str(dest)})
        return {"success": True, "path": str(dest), "size": len(jpeg_bytes)}

    def upload_to_youtube(
        self,
        file_path: str,
        override_meta: Optional[Dict[str, Any]] = None,
        user_id: Optional[int] = None,
        oauth_override: Optional[Dict[str, str]] = None,
        thumbnail_path: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Mengunggah file video ke YouTube menggunakan protokol Resumable Upload resmi Google,
        lalu menyetel thumbnail (manual / sidecar gambar / auto-frame ffmpeg / default).
        Mendukung `oauth_override` (refresh_token khusus per scheduler) agar bisa multi-channel.
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File video tidak ditemukan di: {file_path}")

        override_meta = override_meta or {}
        oauth_override = oauth_override or {}
        settings = self.yt_dal.get_all_settings()

        # Dapatkan token aktif
        token = self._obtain_oauth_token(settings, oauth_override=oauth_override, force_refresh=False)

        file_stat = os.stat(file_path)
        file_size = file_stat.st_size
        file_name = Path(file_path).name
        base_name = Path(file_path).stem
        clean_title = base_name.replace('_', ' ').replace('-', ' ').strip()
        today_str = date.today().isoformat()

        # Format title, description & tags (Hybrid Gemini LLM + Smart Local Rule jika template memakai placeholder / scheduler)
        eff_ai_mode = str(override_meta.get('ai_title_mode') or settings.get('ai_title_mode') or 'hybrid').strip().lower()
        eff_niche = override_meta.get('niche') or settings.get('default_niche')
        category = str(override_meta.get('category') or settings.get('default_category') or '28')
        privacy = override_meta.get('privacy') or settings.get('default_privacy') or 'unlisted'

        title_fmt = (override_meta.get('title') if override_meta.get('title') is not None else settings.get('default_title_format')) or '{filename}'
        desc_fmt = (override_meta.get('description') if override_meta.get('description') is not None else settings.get('default_description')) or ''
        tags_raw = (override_meta.get('tags') if override_meta.get('tags') is not None else settings.get('default_tags')) or ''

        uses_placeholder = ('{filename}' in title_fmt) or ('{smart_title}' in title_fmt)
        smart_meta: Optional[Dict[str, Any]] = None
        if eff_ai_mode != 'off' and uses_placeholder:
            smart_meta = self.generate_smart_metadata(
                raw_filename=file_name,
                category_id=category,
                niche_key=eff_niche,
                ai_mode=eff_ai_mode,
                file_path=file_path,
            )

        if smart_meta:
            smart_title = smart_meta["title"]
            if '{smart_title}' in title_fmt:
                title = title_fmt.replace('{smart_title}', smart_title).replace('{filename}', clean_title).replace('{date}', today_str)
            elif title_fmt.strip() == '{filename}':
                title = smart_title
            else:
                title = title_fmt.replace('{filename}', smart_title).replace('{date}', today_str)

            if not desc_fmt.strip():
                description = smart_meta.get("description") or ""
            else:
                description = (
                    desc_fmt
                    .replace('{smart_title}', smart_title)
                    .replace('{filename}', clean_title)
                    .replace('{date}', today_str)
                )
            if not tags_raw.strip():
                tags_raw = smart_meta.get("tags") or ""
        else:
            title = title_fmt.replace('{smart_title}', clean_title).replace('{filename}', clean_title).replace('{date}', today_str)
            description = desc_fmt.replace('{smart_title}', clean_title).replace('{filename}', clean_title).replace('{date}', today_str)

        title = self._fit_yt_title(title, is_short=False)
        tags = [t.strip() for t in tags_raw.split(',') if t.strip()]

        # Siapkan metadata YouTube
        metadata = {
            "snippet": {
                "title": title,
                "description": description,
                "tags": tags,
                "categoryId": category
            },
            "status": {
                "privacyStatus": privacy,
                "selfDeclaredMadeForKids": False
            }
        }

        # 1. Inisialisasi Resumable Upload Session
        init_url = "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status"
        init_headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json; charset=UTF-8",
            "X-Upload-Content-Type": "video/*",
            "X-Upload-Content-Length": str(file_size)
        }

        init_resp = requests.post(init_url, json=metadata, headers=init_headers, timeout=30)
        # Jika access token ditolak (401), paksa refresh dari refresh_token lalu coba ulang 1x
        if init_resp.status_code == 401:
            new_token = self._obtain_oauth_token(settings, oauth_override=oauth_override, force_refresh=True)
            init_headers["Authorization"] = f"Bearer {new_token}"
            init_resp = requests.post(init_url, json=metadata, headers=init_headers, timeout=30)

        if not init_resp.ok:
            raise ValueError(f"Inisialisasi upload ke YouTube gagal ({init_resp.status_code}): {init_resp.text}")

        location_url = init_resp.headers.get("Location")
        if not location_url:
            raise ValueError("Location header tidak ditemukan dalam respons inisialisasi YouTube API.")

        # 2. Upload file data (Streaming binary)
        with open(file_path, "rb") as f:
            upload_headers = {
                "Content-Type": "video/*",
                "Content-Length": str(file_size)
            }
            up_resp = requests.put(location_url, data=f, headers=upload_headers, timeout=300)

        if not up_resp.ok:
            raise ValueError(f"Upload data video gagal ({up_resp.status_code}): {up_resp.text}")

        res_data = up_resp.json()
        yt_id = res_data.get("id")
        video_url = f"https://youtu.be/{yt_id}"

        # 3. Simpan ke Database
        record = self.yt_dal.create_video_record(
            title=title,
            youtube_id=yt_id,
            description=description,
            tags=", ".join(tags),
            category_id=category,
            privacy_status=privacy,
            video_url=video_url,
            file_name=file_name,
            file_size=file_size,
            status="completed",
            user_id=user_id
        )

        # 4. Atur Thumbnail YouTube (manual -> sidecar -> auto_frame ffmpeg -> custom_default)
        thumb_mode = str(override_meta.get('thumbnail_mode') or settings.get('default_thumbnail_mode') or 'auto_frame').strip().lower()
        explicit_thumb = (thumbnail_path or override_meta.get('thumbnail_path') or '').strip()
        thumb_bytes: Optional[bytes] = None
        thumbnail_set = False
        thumbnail_url: Optional[str] = f"https://i.ytimg.com/vi/{yt_id}/hqdefault.jpg" if yt_id else None
        thumbnail_warning: Optional[str] = None

        if yt_id and thumb_mode != 'none':
            try:
                if explicit_thumb and os.path.exists(explicit_thumb):
                    thumb_bytes = self._prepare_thumbnail_jpeg(explicit_thumb)
                else:
                    sidecar = self._find_sidecar_thumbnail(file_path)
                    if sidecar:
                        thumb_bytes = self._prepare_thumbnail_jpeg(sidecar)
                    elif thumb_mode == 'custom_default':
                        def_thumb = (settings.get('default_thumbnail_path') or '').strip()
                        if def_thumb and os.path.exists(def_thumb):
                            thumb_bytes = self._prepare_thumbnail_jpeg(def_thumb)
                    elif thumb_mode == 'auto_frame':
                        thumb_bytes = self._extract_auto_frame_thumbnail(file_path)
                        if not thumb_bytes:
                            def_thumb = (settings.get('default_thumbnail_path') or '').strip()
                            if def_thumb and os.path.exists(def_thumb):
                                thumb_bytes = self._prepare_thumbnail_jpeg(def_thumb)

                if thumb_bytes:
                    t_res = self.set_video_thumbnail(yt_id, thumb_bytes, oauth_override=oauth_override)
                    thumbnail_set = True
                    thumbnail_url = t_res.get("thumbnail_url") or thumbnail_url
            except Exception as thumb_exc:
                thumbnail_warning = str(thumb_exc)

        return {
            "id": record.id,
            "youtube_id": yt_id,
            "title": title,
            "video_url": video_url,
            "file_name": file_name,
            "file_size": file_size,
            "status": "completed",
            "thumbnail_set": thumbnail_set,
            "thumbnail_url": thumbnail_url,
            "thumbnail_warning": thumbnail_warning,
            "created_at": record.created_at.isoformat() if record.created_at else None
        }

    # =====================================================================
    # AUTO-UPLOAD SCHEDULER ENGINE
    # =====================================================================

    def _normalize_upload_times_list(self, raw_value: Any) -> List[str]:
        """Normalisasi daftar jam upload HH:MM (unik, terurut, maks. 10 slot)."""
        if isinstance(raw_value, list):
            tokens = [str(x).strip() for x in raw_value]
        else:
            tokens = [t.strip() for t in str(raw_value or '').split(',')]
        valid_times: Set[str] = set()
        for t in tokens:
            if re.match(r'^([01]?\d|2[0-3]):[0-5]\d$', t):
                hh, mm = t.split(':')
                valid_times.add(f"{int(hh):02d}:{int(mm):02d}")
        return sorted(valid_times)[:10]

    def _normalize_daily_limit_str(self, raw_value: Any) -> str:
        """Normalisasi kuota harian: 'unlimited' atau integer 1..10."""
        raw_lim = str(raw_value or 'unlimited').strip().lower()
        if raw_lim == 'unlimited':
            return 'unlimited'
        try:
            return str(max(1, min(10, int(raw_lim))))
        except ValueError:
            return '1'

    def _normalize_days_list(self, raw_value: Any) -> List[str]:
        """Normalisasi daftar hari aktif menjadi kode standar ['Mon', ...]."""
        canonical = {"mon": "Mon", "1": "Mon", "tue": "Tue", "2": "Tue", "wed": "Wed", "3": "Wed",
                     "thu": "Thu", "4": "Thu", "fri": "Fri", "5": "Fri", "sat": "Sat", "6": "Sat", "sun": "Sun", "0": "Sun", "7": "Sun"}
        if isinstance(raw_value, list):
            tokens = [str(x).strip().lower() for x in raw_value]
        else:
            tokens = [x.strip().lower() for x in str(raw_value or 'Mon,Tue,Wed,Thu,Fri').split(',')]
        res: List[str] = []
        for tok in tokens:
            code = canonical.get(tok)
            if code and code not in res:
                res.append(code)
        return res

    def _get_local_now(self, settings: Dict[str, Any]) -> datetime:
        """Mengambil waktu lokal berdasarkan offset zona waktu (default UTC+7 / WIB)."""
        raw_off = settings.get('scheduler_timezone_offset', settings.get('timezone_offset', '7')) or '7'
        try:
            offset_hours = int(raw_off)
        except (TypeError, ValueError):
            offset_hours = 7
        return datetime.utcnow() + timedelta(hours=offset_hours)

    def _parse_upload_times(self, settings: Dict[str, Any]) -> List[str]:
        """Mengurai daftar jam upload berformat HH:MM (unik dan terurut)."""
        if 'upload_times' in settings and settings.get('upload_times') is not None:
            return self._normalize_upload_times_list(settings.get('upload_times'))
        raw = str(settings.get('scheduler_upload_times', '') or '').strip()
        if not raw:
            candidates = [settings.get('scheduler_time_1', ''), settings.get('scheduler_time_2', '')]
            raw = ",".join(c for c in candidates if c)
        return self._normalize_upload_times_list(raw)

    def _parse_active_weekdays(self, settings: Dict[str, Any]) -> Set[int]:
        """Mengurai hari aktif ke set indeks weekday Python (0=Senin .. 6=Minggu)."""
        raw = settings.get('active_days', settings.get('scheduler_active_days', 'Mon,Tue,Wed,Thu,Fri'))
        tokens = [str(x) for x in raw] if isinstance(raw, list) else str(raw).split(',')
        result: Set[int] = set()
        for token in tokens:
            key = token.strip().lower()
            if key in _DAY_KEY_TO_WEEKDAY:
                result.add(_DAY_KEY_TO_WEEKDAY[key])
        return result

    def get_uploaded_records_map(self) -> Dict[str, datetime]:
        """Peta permanen file_name -> waktu upload sukses di database (tidak dihapus saat cleanup file)."""
        rows = (
            self.db.query(YouTubeUpload.file_name, YouTubeUpload.created_at)
            .filter(
                YouTubeUpload.status.in_(["completed", "published"]),
                YouTubeUpload.file_name.isnot(None),
                YouTubeUpload.file_name != ""
            )
            .order_by(YouTubeUpload.created_at.asc())
            .all()
        )
        mapping: Dict[str, datetime] = {}
        for row in rows:
            if isinstance(row, (tuple, list)) and len(row) >= 2:
                fname, created_at = row[0], row[1]
            elif hasattr(row, "file_name"):
                fname, created_at = row.file_name, getattr(row, "created_at", None)
            else:
                continue
            if fname:
                mapping[fname] = (created_at or datetime.utcnow()).replace(tzinfo=None)
        return mapping

    def get_uploaded_filenames(self) -> Set[str]:
        """Daftar nama file yang sudah sukses diupload ke YouTube agar tidak terupload ganda."""
        rows = (
            self.db.query(YouTubeUpload.file_name)
            .filter(YouTubeUpload.status.in_(["completed", "published"]))
            .all()
        )
        return {r[0] for r in rows if r and r[0]}

    def cleanup_uploaded_files(self, folder: str, retention_days: int = 7, source_label: str = "YouTube Scheduler") -> Dict[str, Any]:
        """
        Menghapus file video asli dari disk jika sudah sukses terupload dan berusia >= retention_days,
        SAMBIL tetap menjaga log di tabel `youtube_uploads` secara permanen agar file duplikat
        dengan nama sama yang dimasukkan ulang akan tersapu dan tidak pernah terupload 2x.
        """
        try:
            days_val = int(retention_days)
        except (TypeError, ValueError):
            days_val = 7
        if days_val <= 0:
            return {"skipped": True, "reason": "disabled", "deleted_count": 0, "deleted_files": []}

        if not (folder or "").strip():
            return {"skipped": True, "reason": "no_folder", "deleted_count": 0, "deleted_files": []}

        try:
            target_dir = resolve_scheduler_path(folder, expect_dir=True)
        except Exception as exc:
            return {"skipped": True, "reason": "invalid_folder", "message": str(exc), "deleted_count": 0, "deleted_files": []}

        uploaded_map = self.get_uploaded_records_map()
        cutoff = datetime.utcnow() - timedelta(days=days_val)
        deleted_files: List[str] = []
        skipped_recent = 0

        for entry in sorted(target_dir.iterdir(), key=lambda p: p.name.lower()):
            if not entry.is_file() or entry.suffix.lower() not in VIDEO_EXTENSIONS:
                continue
            uploaded_at = uploaded_map.get(entry.name)
            if not uploaded_at:
                continue
            if uploaded_at <= cutoff:
                try:
                    entry.unlink()
                    deleted_files.append(entry.name)
                except Exception as exc:
                    print(f" ⚠️ [CLEANUP] Gagal menghapus file '{entry.name}': {exc}")
            else:
                skipped_recent += 1

        if deleted_files:
            ActivityLogDAL(self.db).create_log(
                log_type="youtube_cleanup",
                message=f"[{source_label}] Menyapu {len(deleted_files)} file terupload (>= {days_val} hari): {', '.join(deleted_files[:5])}",
                meta={"folder": str(target_dir), "retention_days": days_val, "deleted_files": deleted_files}
            )

        return {
            "skipped": False,
            "folder": str(target_dir),
            "retention_days": days_val,
            "deleted_count": len(deleted_files),
            "deleted_files": deleted_files,
            "skipped_recent": skipped_recent,
            "cleaned_at": datetime.utcnow().isoformat() + "Z"
        }

    def count_uploads_today(self, settings: Dict[str, str]) -> int:
        """Menghitung jumlah upload sukses hari ini berdasarkan zona waktu lokal."""
        try:
            offset_hours = int(settings.get('scheduler_timezone_offset', '7') or '7')
        except ValueError:
            offset_hours = 7
        local_now = datetime.utcnow() + timedelta(hours=offset_hours)
        local_midnight_utc = datetime(local_now.year, local_now.month, local_now.day) - timedelta(hours=offset_hours)
        return (
            self.db.query(YouTubeUpload)
            .filter(
                YouTubeUpload.status.in_(["completed", "published"]),
                YouTubeUpload.created_at >= local_midnight_utc
            )
            .count()
        )

    def _compute_next_schedule_info(self, settings: Dict[str, str], local_now: datetime) -> str:
        """Menghasilkan ringkasan jadwal eksekusi berikutnya untuk UI."""
        if settings.get('scheduler_enabled', '0') != '1':
            return "Scheduler nonaktif"
        mode = settings.get('scheduler_mode', 'asap')
        if mode == 'asap':
            return "Seketika saat ada video baru (cek tiap 1 menit)"
        if mode == 'periodically':
            interval = settings.get('scheduler_interval_minutes', '30') or '30'
            return f"Berkala setiap {interval} menit"

        times = self._parse_upload_times(settings)
        if not times:
            return "Belum ada jam upload yang dipilih"
        now_hhmm = local_now.strftime("%H:%M")
        upcoming_today = [t for t in times if t >= now_hhmm]
        if upcoming_today and local_now.weekday() in self._parse_active_weekdays(settings):
            return f"Hari ini pukul {upcoming_today[0]} (UTC+{settings.get('scheduler_timezone_offset', '7')})"
        return f"Jadwal berikutnya: {', '.join(times)} (UTC+{settings.get('scheduler_timezone_offset', '7')})"

    def _resolve_scheduler_owner(self, settings: Dict[str, str]):
        """Mengambil pemilik aktif scheduler berdasarkan user_id (otomatis mengikuti perubahan username)."""
        from app.models.entities import User, Role
        owner_id_raw = (settings.get('scheduler_owner_id') or '').strip()
        if owner_id_raw.isdigit():
            owner = self.db.query(User).filter(User.id == int(owner_id_raw), User.is_active.is_(True)).first()
            if owner:
                return owner
        return (
            self.db.query(User)
            .join(User.roles)
            .filter(Role.name == "ADMIN", User.is_active.is_(True))
            .order_by(User.id.asc())
            .first()
        )

    def get_scheduler_status(self) -> Dict[str, Any]:
        """Mengembalikan status live Auto-Upload Scheduler untuk ditampilkan di UI."""
        settings = self.get_settings(mask_secret=True)
        local_now = self._get_local_now(settings)
        uploaded_today = self.count_uploads_today(settings)
        owner = self._resolve_scheduler_owner(settings)
        mode = settings.get('scheduler_mode', 'asap')
        if mode == 'time':
            mode = 'specific_days'
        return {
            "enabled": settings.get('scheduler_enabled', '0') == '1',
            "is_busy": _SCHEDULER_RUN_LOCK.locked(),
            "status": settings.get('scheduler_last_status', 'idle') or 'idle',
            "message": settings.get('scheduler_last_message', ''),
            "folder": settings.get('scheduler_folder', ''),
            "mode": mode,
            "owner_username": owner.username if owner else '',
            "upload_times": self._parse_upload_times(settings),
            "active_days": [d.strip() for d in settings.get('scheduler_active_days', '').split(',') if d.strip()],
            "interval_minutes": int(settings.get('scheduler_interval_minutes', '30') or '30'),
            "daily_limit": settings.get('scheduler_daily_limit', 'unlimited') or 'unlimited',
            "timezone_offset": settings.get('scheduler_timezone_offset', '7') or '7',
            "privacy": settings.get('scheduler_privacy', 'public') or 'public',
            "thumbnail_mode": settings.get('scheduler_thumbnail_mode', 'auto_frame') or 'auto_frame',
            "auto_delete_days": int(settings.get('scheduler_auto_delete_days', '7') or '7'),
            "last_cleanup_at": settings.get('scheduler_last_cleanup_at', ''),
            "deleted_files_count": int(settings.get('scheduler_deleted_count', '0') or '0'),
            "uploaded_today": uploaded_today,
            "last_run_at": settings.get('scheduler_last_run_at', ''),
            "last_upload_at": settings.get('scheduler_last_upload_at', ''),
            "next_schedule_info": self._compute_next_schedule_info(settings, local_now),
        }

    def _evaluate_schedule_gate(
        self,
        mode: str,
        local_now: datetime,
        active_days: Set[int],
        upload_times: List[str],
        ran_slots: Set[str],
        interval_minutes: int,
        last_upload_at_str: str,
        tz_offset: str,
        pending_count: int
    ) -> Dict[str, Any]:
        """Menilai apakah jadwal mengizinkan eksekusi upload pada menit ini."""
        if mode == 'time':
            mode = 'specific_days'

        if mode == 'specific_days':
            if local_now.weekday() not in active_days:
                return {"allowed": False, "reason": "inactive_day", "message": "Menunggu hari aktif yang dipilih."}
            if not upload_times:
                return {"allowed": False, "reason": "no_upload_times", "message": "Belum ada jam upload yang dipilih pada mode Hari & Jam Tertentu."}
            now_mins = local_now.hour * 60 + local_now.minute
            for slot in upload_times:
                if slot in ran_slots:
                    continue
                sh, sm = map(int, slot.split(':'))
                if 0 <= (now_mins - (sh * 60 + sm)) <= 14:
                    return {"allowed": True, "matched_slot": slot}
            return {
                "allowed": False,
                "reason": "waiting_time_slot",
                "message": f"Menunggu jam upload berikutnya ({', '.join(upload_times)} UTC+{tz_offset}). {pending_count} video antre."
            }

        if mode == 'periodically':
            iv = max(1, int(interval_minutes or 30))
            if last_upload_at_str:
                try:
                    last_up = datetime.fromisoformat(last_upload_at_str.replace('Z', ''))
                    elapsed_mins = (datetime.utcnow() - last_up).total_seconds() / 60.0
                    if elapsed_mins < iv:
                        rem = max(1, int(round(iv - elapsed_mins)))
                        return {
                            "allowed": False,
                            "reason": "waiting_interval",
                            "message": f"Menunggu interval berkala ({rem} menit lagi). {pending_count} video antre."
                        }
                except ValueError:
                    pass
        return {"allowed": True, "matched_slot": None}

    def run_scheduler_cycle(self, force: bool = False) -> Dict[str, Any]:
        """
        Menjalankan 1 siklus pengecekan & auto-upload dari folder scheduler.
        Jika force=False, mematuhi status aktif, hari aktif, jam upload pilihan, interval, dan batas harian.
        """
        if not _SCHEDULER_RUN_LOCK.acquire(blocking=False):
            return {"skipped": True, "reason": "busy", "message": "Proses upload scheduler sedang berjalan."}

        try:
            settings = self.yt_dal.get_all_settings()
            now_iso = datetime.utcnow().isoformat() + 'Z'
            local_now = self._get_local_now(settings)

            if not force and settings.get('scheduler_enabled', '0') != '1':
                return {"skipped": True, "reason": "disabled"}

            self.yt_dal.set_setting('scheduler_last_run_at', now_iso)

            folder = settings.get('scheduler_folder', '').strip()
            if not folder:
                msg = "Path folder scheduler belum diatur."
                self.yt_dal.set_settings({'scheduler_last_status': 'error', 'scheduler_last_message': msg})
                return {"skipped": True, "reason": "no_folder", "message": msg}

            try:
                target_dir = resolve_scheduler_path(folder, expect_dir=True)
            except Exception as exc:
                msg = str(exc)
                self.yt_dal.set_settings({'scheduler_last_status': 'error', 'scheduler_last_message': msg})
                return {"skipped": True, "reason": "invalid_folder", "message": msg}

            # Jalankan pembersihan file lama (>= N hari di disk yang log-nya ada di DB) sebelum scan antrean
            ret_days = int(settings.get('scheduler_auto_delete_days', '7') or '7')
            if ret_days > 0:
                clean_res = self.cleanup_uploaded_files(str(target_dir), retention_days=ret_days, source_label="Global Scheduler")
                if clean_res.get("deleted_count", 0) > 0:
                    total_del = int(settings.get('scheduler_deleted_count', '0') or '0') + clean_res["deleted_count"]
                    self.yt_dal.set_settings({
                        'scheduler_last_cleanup_at': clean_res['cleaned_at'],
                        'scheduler_deleted_count': str(total_del)
                    })

            if not settings.get('client_id', '').strip() or not settings.get('client_secret', '').strip() or not settings.get('refresh_token', '').strip():
                msg = "Kredensial Google OAuth (Client ID / Secret / Refresh Token) belum lengkap."
                self.yt_dal.set_settings({'scheduler_last_status': 'error', 'scheduler_last_message': msg})
                return {"skipped": True, "reason": "no_oauth", "message": msg}

            # Periksa batas maksimal harian
            daily_limit_raw = (settings.get('scheduler_daily_limit', 'unlimited') or 'unlimited').strip().lower()
            uploaded_today = self.count_uploads_today(settings)
            if daily_limit_raw != 'unlimited':
                try:
                    limit_num = int(daily_limit_raw)
                except ValueError:
                    limit_num = 0
                if limit_num > 0 and uploaded_today >= limit_num:
                    msg = f"Kuota harian tercapai ({uploaded_today}/{limit_num} video hari ini)."
                    self.yt_dal.set_settings({'scheduler_last_status': 'waiting_quota', 'scheduler_last_message': msg})
                    return {"skipped": True, "reason": "daily_limit", "message": msg}

            # Cari video yang belum terupload (tetap cek DB log permanen agar tidak upload 2x)
            uploaded_names = self.get_uploaded_filenames()
            pending_files = [
                entry for entry in sorted(target_dir.iterdir(), key=lambda p: p.name.lower())
                if entry.is_file() and entry.suffix.lower() in VIDEO_EXTENSIONS and entry.name not in uploaded_names
            ]
            if not pending_files:
                msg = f"Semua video di '{target_dir}' sudah terupload ({len(uploaded_names)} riwayat)."
                self.yt_dal.set_settings({'scheduler_last_status': 'idle', 'scheduler_last_message': msg})
                return {"skipped": True, "reason": "no_pending_files", "message": msg}

            mode = settings.get('scheduler_mode', 'asap')
            matched_slot: Optional[str] = None
            today_str = local_now.strftime("%Y-%m-%d")
            ran_slots = set()
            if settings.get('scheduler_last_slot_date') == today_str:
                ran_slots = {s.strip() for s in settings.get('scheduler_last_slot_times', '').split(',') if s.strip()}

            if not force:
                try:
                    interval_mins = int(settings.get('scheduler_interval_minutes', '30') or '30')
                except ValueError:
                    interval_mins = 30
                gate = self._evaluate_schedule_gate(
                    mode=mode,
                    local_now=local_now,
                    active_days=self._parse_active_weekdays(settings),
                    upload_times=self._parse_upload_times(settings),
                    ran_slots=ran_slots,
                    interval_minutes=interval_mins,
                    last_upload_at_str=settings.get('scheduler_last_upload_at', '').strip(),
                    tz_offset=settings.get('scheduler_timezone_offset', '7') or '7',
                    pending_count=len(pending_files)
                )
                if not gate.get("allowed"):
                    self.yt_dal.set_settings({'scheduler_last_status': 'waiting_schedule', 'scheduler_last_message': gate['message']})
                    return {"skipped": True, "reason": gate["reason"], "message": gate["message"]}
                matched_slot = gate.get("matched_slot")

            # Eksekusi upload video berikutnya
            next_file = pending_files[0]
            self.yt_dal.set_settings({
                'scheduler_last_status': 'uploading',
                'scheduler_last_message': f"Sedang mengupload '{next_file.name}' ke YouTube..."
            })

            try:
                owner = self._resolve_scheduler_owner(settings)
                eff_privacy = (settings.get('scheduler_privacy') or settings.get('default_privacy') or 'public').strip().lower()
                if eff_privacy not in ('public', 'unlisted', 'private'):
                    eff_privacy = 'public'
                eff_thumb_mode = (settings.get('scheduler_thumbnail_mode') or settings.get('default_thumbnail_mode') or 'auto_frame').strip().lower()
                upload_res = self.upload_to_youtube(
                    str(next_file),
                    override_meta={
                        "privacy": eff_privacy,
                        "thumbnail_mode": eff_thumb_mode,
                        "niche": settings.get('default_niche'),
                        "ai_title_mode": settings.get('ai_title_mode', 'hybrid'),
                    },
                    user_id=owner.id if owner else None
                )
                done_iso = datetime.utcnow().isoformat() + 'Z'
                updates: Dict[str, Any] = {
                    'scheduler_last_upload_at': done_iso,
                    'scheduler_last_status': 'success',
                    'scheduler_last_message': f"Berhasil upload '{next_file.name}' -> {upload_res.get('video_url', '')}"
                }
                if matched_slot:
                    ran_slots.add(matched_slot)
                    updates['scheduler_last_slot_date'] = today_str
                    updates['scheduler_last_slot_times'] = ','.join(sorted(ran_slots))
                self.yt_dal.set_settings(updates)
                return {"uploaded": True, "file": next_file.name, **upload_res}
            except Exception as exc:
                err_msg = f"Gagal upload '{next_file.name}': {exc}"
                self.yt_dal.set_settings({
                    'scheduler_last_status': 'error',
                    'scheduler_last_message': err_msg
                })
                return {"uploaded": False, "error": err_msg}
        finally:
            _SCHEDULER_RUN_LOCK.release()

    # =====================================================================
    # MULTI-SCHEDULER YOUTUBE PROFILES (TERHUBUNG KE SMART SCHEDULER)
    # =====================================================================

    def _build_schedule_payload(self, data: Dict[str, Any], existing_payload: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Menyusun & menormalisasi payload profil YouTube Scheduler pada tabel `schedules`."""
        base = dict(existing_payload or {})
        settings = self.yt_dal.get_all_settings()

        mode = str(data.get("mode", base.get("mode", "specific_days")) or "specific_days").strip()
        if mode == "time":
            mode = "specific_days"
        if mode not in ("asap", "specific_days", "periodically"):
            mode = "asap"

        raw_days = data.get("active_days", data.get("days", base.get("active_days", ["Mon", "Tue", "Wed", "Thu", "Fri"])))
        active_days = self._normalize_days_list(raw_days)

        raw_times = data.get("upload_times", base.get("upload_times", ["09:00", "17:00"]))
        upload_times = self._normalize_upload_times_list(raw_times)

        try:
            interval_mins = max(1, min(1440, int(data.get("interval_minutes", base.get("interval_minutes", 30)) or 30)))
        except (TypeError, ValueError):
            interval_mins = 30

        daily_limit = self._normalize_daily_limit_str(data.get("daily_limit", base.get("daily_limit", "2")))

        try:
            ret_days = max(0, min(365, int(data.get("auto_delete_days", base.get("auto_delete_days", 7)))))
        except (TypeError, ValueError):
            ret_days = 7

        tz_offset = str(data.get("timezone_offset", base.get("timezone_offset", "7")) or "7").strip()

        # Token OAuth khusus profil (opsional - kosong = pakai OAuth global di tab Pengaturan)
        if "refresh_token" in data:
            rt = str(data.get("refresh_token") or "").strip()
            if rt == "__KEEP__":
                refresh_tok = base.get("refresh_token", "")
            elif rt == "__CLEAR__":
                refresh_tok = ""
            else:
                refresh_tok = rt
        else:
            refresh_tok = base.get("refresh_token", "")

        # Reset ran_slots saat konfigurasi waktu berubah agar perubahan jadwal langsung efektif
        reset_slots = "upload_times" in data or "mode" in data

        eff_niche = str(data.get("niche", base.get("niche", "")) or "").strip().lower()
        niche_obj = self._resolve_niche(eff_niche, data.get("category", base.get("category", settings.get("default_category", "28")))) if eff_niche else None
        eff_cat = str(data.get("category") or (niche_obj["youtube_category_id"] if niche_obj else base.get("category", settings.get("default_category", "28"))) or "28")
        default_tags_for_cat = (niche_obj["tags"] if niche_obj and niche_obj.get("tags") else CATEGORY_DEFAULT_TAGS.get(eff_cat, settings.get("default_tags", "")))
        eff_ai_mode = str(data.get("ai_title_mode", base.get("ai_title_mode", settings.get("ai_title_mode", "hybrid"))) or "hybrid").strip().lower()
        if eff_ai_mode not in ("off", "local", "gemini", "hybrid"):
            eff_ai_mode = "hybrid"
        eff_privacy = str(data.get("privacy", base.get("privacy", settings.get("scheduler_privacy") or settings.get("default_privacy") or "public")) or "public").strip().lower()
        if eff_privacy not in ("public", "unlisted", "private"):
            eff_privacy = "public"
        eff_thumb_mode = str(data.get("thumbnail_mode", base.get("thumbnail_mode", settings.get("scheduler_thumbnail_mode") or "auto_frame")) or "auto_frame").strip().lower()
        if eff_thumb_mode not in ("auto_frame", "custom_default", "none"):
            eff_thumb_mode = "auto_frame"

        payload = {
            "folder": str(data.get("folder", base.get("folder", "")) or "").strip(),
            "mode": mode,
            "active_days": active_days,
            "upload_times": upload_times,
            "interval_minutes": interval_mins,
            "daily_limit": daily_limit,
            "timezone_offset": tz_offset,
            "auto_delete_days": ret_days,
            "title_format": str(data.get("title_format", base.get("title_format", settings.get("default_title_format", "{filename}"))) or "{filename}"),
            "description": str(data.get("description", base.get("description", settings.get("default_description", ""))) or ""),
            "tags": str(data.get("tags", base.get("tags", default_tags_for_cat)) or ""),
            "privacy": eff_privacy,
            "category": eff_cat,
            "niche": eff_niche or (niche_obj["key"] if niche_obj else settings.get("default_niche", "diskusi_kritis")),
            "ai_title_mode": eff_ai_mode,
            "thumbnail_mode": eff_thumb_mode,
            "refresh_token": refresh_tok,
            "owner_id": str(data.get("owner_id", base.get("owner_id", settings.get("scheduler_owner_id", ""))) or ""),
            "last_status": base.get("last_status", "idle"),
            "last_message": base.get("last_message", ""),
            "last_upload_at": base.get("last_upload_at", ""),
            "last_slot_date": base.get("last_slot_date", ""),
            "last_slot_times": [] if reset_slots else list(base.get("last_slot_times", [])),
            "today_upload_date": base.get("today_upload_date", ""),
            "today_upload_count": int(base.get("today_upload_count", 0) or 0),
            "last_cleanup_at": base.get("last_cleanup_at", ""),
            "deleted_files_count": int(base.get("deleted_files_count", 0) or 0),
        }
        return payload

    def _serialize_youtube_schedule(self, sc: Schedule) -> Dict[str, Any]:
        """Mengubah baris `Schedule` YouTube menjadi DTO aman untuk API & UI."""
        payload = self._build_schedule_payload({}, existing_payload=sc.action_payload or {})
        local_now = self._get_local_now({"timezone_offset": payload["timezone_offset"]})
        today_str = local_now.strftime("%Y-%m-%d")
        uploaded_today = payload["today_upload_count"] if payload["today_upload_date"] == today_str else 0

        rt = payload.get("refresh_token", "")
        masked_rt = f"...{rt[-6:]}" if len(rt) > 8 else ("***" if rt else "")

        return {
            "id": sc.id,
            "title": sc.title,
            "description_note": sc.description or "",
            "enabled": bool(sc.enabled),
            "recurrence": sc.recurrence or "daily",
            "days": payload["active_days"],
            "folder": payload["folder"],
            "mode": payload["mode"],
            "active_days": payload["active_days"],
            "upload_times": payload["upload_times"],
            "interval_minutes": payload["interval_minutes"],
            "daily_limit": payload["daily_limit"],
            "timezone_offset": payload["timezone_offset"],
            "auto_delete_days": payload["auto_delete_days"],
            "title_format": payload["title_format"],
            "description": payload["description"],
            "tags": payload["tags"],
            "privacy": payload["privacy"],
            "category": payload["category"],
            "niche": payload["niche"],
            "ai_title_mode": payload["ai_title_mode"],
            "thumbnail_mode": payload["thumbnail_mode"],
            "has_custom_token": bool(rt),
            "refresh_token_masked": masked_rt,
            "uploaded_today": uploaded_today,
            "last_status": payload["last_status"],
            "last_message": payload["last_message"],
            "last_upload_at": payload["last_upload_at"],
            "last_cleanup_at": payload["last_cleanup_at"],
            "deleted_files_count": payload["deleted_files_count"],
            "last_run": sc.last_run.isoformat() + "Z" if sc.last_run else None,
            "created_at": sc.created_at.isoformat() + "Z" if sc.created_at else None,
        }

    def list_youtube_schedules(self) -> List[Dict[str, Any]]:
        """Mengambil semua profil YouTube Scheduler yang terhubung dengan Smart Scheduler."""
        rows = (
            self.db.query(Schedule)
            .filter((Schedule.type == "youtube") | (Schedule.action_type == "youtube_upload"))
            .order_by(Schedule.id.asc())
            .all()
        )
        return [self._serialize_youtube_schedule(sc) for sc in rows]

    def create_youtube_schedule(self, data: Dict[str, Any], user_id: Optional[int] = None) -> Dict[str, Any]:
        """Membuat profil YouTube Scheduler baru di tabel `schedules` (sinkron dengan Smart Scheduler)."""
        title = str(data.get("title") or "").strip()
        if not title:
            raise ValueError("Nama profil scheduler wajib diisi!")
        if user_id and not data.get("owner_id"):
            data = {**data, "owner_id": str(user_id)}

        payload = self._build_schedule_payload(data)
        enabled = bool(data.get("enabled", True))
        payload["last_status"] = "waiting_schedule" if enabled else "idle"
        payload["last_message"] = (
            f"Profil '{title}' aktif memantau '{payload['folder'] or '-'}' (retensi {payload['auto_delete_days']} hari)."
            if enabled else f"Profil '{title}' disimpan (nonaktif)."
        )

        rec = "interval" if payload["mode"] == "periodically" else ("daily" if len(payload["active_days"]) == 7 else "custom")
        desc_note = str(data.get("description_note") or f"Auto-upload folder {payload['folder']} | retensi {payload['auto_delete_days']}h").strip()
        cron_hint = ", ".join(payload["upload_times"]) if payload["mode"] == "specific_days" else (f"Tiap {payload['interval_minutes']}m" if payload["mode"] == "periodically" else "ASAP")

        sc = ScheduleDAL(self.db).create({
            "title": title,
            "type": "youtube",
            "description": desc_note,
            "cron": cron_hint,
            "recurrence": rec,
            "days": payload["active_days"],
            "action_type": "youtube_upload",
            "action_payload": payload,
            "enabled": enabled,
            "created_by": user_id,
        })
        return self._serialize_youtube_schedule(sc)

    def update_youtube_schedule(self, schedule_id: int, data: Dict[str, Any]) -> Dict[str, Any]:
        """Memperbarui profil YouTube Scheduler yang ada (termasuk pengaturan folder, template, kuota, retensi)."""
        dal = ScheduleDAL(self.db)
        sc = dal.get_by_id(schedule_id)
        if not sc or (sc.type != "youtube" and sc.action_type != "youtube_upload"):
            raise ValueError("Profil scheduler YouTube tidak ditemukan!")

        payload = self._build_schedule_payload(data, existing_payload=sc.action_payload or {})
        enabled = bool(data["enabled"]) if "enabled" in data else bool(sc.enabled)
        title = str(data.get("title") or sc.title).strip()

        payload["last_status"] = "waiting_schedule" if enabled else "idle"
        payload["last_message"] = (
            f"Pengaturan '{title}' diperbarui (kuota: {payload['daily_limit']}/hari, hapus file: {payload['auto_delete_days']}h)."
            if enabled else f"Profil '{title}' dinonaktifkan."
        )

        rec = "interval" if payload["mode"] == "periodically" else ("daily" if len(payload["active_days"]) == 7 else "custom")
        cron_hint = ", ".join(payload["upload_times"]) if payload["mode"] == "specific_days" else (f"Tiap {payload['interval_minutes']}m" if payload["mode"] == "periodically" else "ASAP")
        desc_note = str(data["description_note"]).strip() if data.get("description_note") is not None else f"Auto-upload folder {payload['folder']} | retensi {payload['auto_delete_days']}h"

        updated = dal.update(schedule_id, {
            "title": title,
            "type": "youtube",
            "description": desc_note,
            "cron": cron_hint,
            "recurrence": rec,
            "days": payload["active_days"],
            "action_type": "youtube_upload",
            "action_payload": payload,
            "enabled": enabled,
        })
        return self._serialize_youtube_schedule(updated)

    def delete_youtube_schedule(self, schedule_id: int) -> bool:
        """Menghapus profil YouTube Scheduler (log upload `youtube_uploads` tetap utuh)."""
        dal = ScheduleDAL(self.db)
        sc = dal.get_by_id(schedule_id)
        if not sc or (sc.type != "youtube" and sc.action_type != "youtube_upload"):
            return False
        return dal.delete(schedule_id)

    def cleanup_schedule_profile(self, schedule_id: int) -> Dict[str, Any]:
        """Menjalankan pembersihan file lama (>= auto_delete_days) + file duplikat pada 1 profil secara manual."""
        dal = ScheduleDAL(self.db)
        sc = dal.get_by_id(schedule_id)
        if not sc or (sc.type != "youtube" and sc.action_type != "youtube_upload"):
            raise ValueError("Profil scheduler YouTube tidak ditemukan!")

        payload = self._build_schedule_payload({}, existing_payload=sc.action_payload or {})
        res = self.cleanup_uploaded_files(
            folder=payload["folder"],
            retention_days=payload["auto_delete_days"],
            source_label=sc.title,
        )
        if not res.get("skipped"):
            payload["last_cleanup_at"] = res["cleaned_at"]
            payload["deleted_files_count"] = int(payload.get("deleted_files_count", 0)) + int(res.get("deleted_count", 0))
            payload["last_message"] = (
                f"Cleanup selesai: {res['deleted_count']} file lama/duplikat dihapus (log DB tetap aman)."
            )
            dal.update(sc.id, {"action_payload": payload})
        return {**res, "profile": sc.title, "schedule_id": sc.id}

    def run_schedule_profile(self, sc: Schedule, force: bool = False) -> Dict[str, Any]:
        """Menjalankan 1 siklus upload + 7-day cleanup untuk satu profil `Schedule` YouTube."""
        if not _SCHEDULER_RUN_LOCK.acquire(blocking=False):
            return {"skipped": True, "reason": "busy", "schedule_id": sc.id, "message": "Proses upload scheduler sedang berjalan."}

        try:
            dal = ScheduleDAL(self.db)
            fresh = dal.get_by_id(sc.id) or sc
            payload = self._build_schedule_payload({}, existing_payload=fresh.action_payload or {})

            if not force and not fresh.enabled:
                return {"skipped": True, "reason": "disabled", "schedule_id": fresh.id}

            now_utc = datetime.utcnow()
            local_now = self._get_local_now({"timezone_offset": payload["timezone_offset"]})
            today_str = local_now.strftime("%Y-%m-%d")

            def _save_state(status_val: str, msg_val: str, extra: Optional[Dict[str, Any]] = None) -> None:
                new_p = {**payload, **(extra or {}), "last_status": status_val, "last_message": msg_val}
                dal.update(fresh.id, {"last_run": now_utc, "action_payload": new_p})

            folder = payload["folder"]
            if not folder:
                msg = f"[{fresh.title}] Path folder belum diatur."
                _save_state("error", msg)
                return {"skipped": True, "reason": "no_folder", "schedule_id": fresh.id, "message": msg}

            try:
                target_dir = resolve_scheduler_path(folder, expect_dir=True)
            except Exception as exc:
                msg = f"[{fresh.title}] {exc}"
                _save_state("error", msg)
                return {"skipped": True, "reason": "invalid_folder", "schedule_id": fresh.id, "message": msg}

            # 1. Jalankan auto-hapus file yang sukses terupload >= auto_delete_days (termasuk duplikat nama file yang dimasukkan ulang)
            if int(payload.get("auto_delete_days", 7)) > 0:
                clean_res = self.cleanup_uploaded_files(
                    folder=str(target_dir),
                    retention_days=int(payload["auto_delete_days"]),
                    source_label=fresh.title,
                )
                if clean_res.get("deleted_count", 0) > 0:
                    payload["last_cleanup_at"] = clean_res["cleaned_at"]
                    payload["deleted_files_count"] = int(payload.get("deleted_files_count", 0)) + clean_res["deleted_count"]

            # 2. Validasi kredensial OAuth (profil khusus atau global)
            settings = self.yt_dal.get_all_settings()
            eff_refresh = payload.get("refresh_token") or settings.get("refresh_token", "").strip()
            if not settings.get("client_id", "").strip() or not settings.get("client_secret", "").strip() or not eff_refresh:
                msg = f"[{fresh.title}] Kredensial Google OAuth (Client ID / Secret / Refresh Token) belum lengkap."
                _save_state("error", msg)
                return {"skipped": True, "reason": "no_oauth", "schedule_id": fresh.id, "message": msg}

            # 3. Cek kuota harian khusus profil ini
            uploaded_today = payload["today_upload_count"] if payload["today_upload_date"] == today_str else 0
            limit_raw = payload["daily_limit"]
            if limit_raw != "unlimited":
                try:
                    limit_num = int(limit_raw)
                except ValueError:
                    limit_num = 0
                if limit_num > 0 and uploaded_today >= limit_num:
                    msg = f"[{fresh.title}] Kuota harian tercapai ({uploaded_today}/{limit_num} video hari ini)."
                    _save_state("waiting_quota", msg)
                    return {"skipped": True, "reason": "daily_limit", "schedule_id": fresh.id, "message": msg}

            # 4. Scan video belum terupload dengan selalu cek log permanen database (`youtube_uploads`)
            uploaded_names = self.get_uploaded_filenames()
            pending_files = [
                entry for entry in sorted(target_dir.iterdir(), key=lambda p: p.name.lower())
                if entry.is_file() and entry.suffix.lower() in VIDEO_EXTENSIONS and entry.name not in uploaded_names
            ]
            if not pending_files:
                msg = f"[{fresh.title}] Semua video di '{target_dir}' sudah ada di log upload DB ({len(uploaded_names)} riwayat)."
                _save_state("idle", msg)
                return {"skipped": True, "reason": "no_pending_files", "schedule_id": fresh.id, "message": msg}

            ran_slots = set(payload.get("last_slot_times", [])) if payload.get("last_slot_date") == today_str else set()
            matched_slot: Optional[str] = None
            if not force:
                gate = self._evaluate_schedule_gate(
                    mode=payload["mode"],
                    local_now=local_now,
                    active_days=self._parse_active_weekdays({"active_days": payload["active_days"]}),
                    upload_times=payload["upload_times"],
                    ran_slots=ran_slots,
                    interval_minutes=payload["interval_minutes"],
                    last_upload_at_str=payload.get("last_upload_at", ""),
                    tz_offset=payload["timezone_offset"],
                    pending_count=len(pending_files),
                )
                if not gate.get("allowed"):
                    _save_state("waiting_schedule", gate["message"])
                    return {"skipped": True, "reason": gate["reason"], "schedule_id": fresh.id, "message": gate["message"]}
                matched_slot = gate.get("matched_slot")

            # 5. Eksekusi upload dengan template & token milik profil ini
            next_file = pending_files[0]
            _save_state("uploading", f"[{fresh.title}] Sedang mengupload '{next_file.name}'...")

            try:
                owner = self._resolve_scheduler_owner({"scheduler_owner_id": payload.get("owner_id", "")})
                override_meta = {
                    "title": payload["title_format"],
                    "description": payload["description"],
                    "tags": payload["tags"],
                    "privacy": payload["privacy"],
                    "category": payload["category"],
                    "niche": payload["niche"],
                    "ai_title_mode": payload["ai_title_mode"],
                    "thumbnail_mode": payload["thumbnail_mode"],
                }
                oauth_ov = {"refresh_token": payload["refresh_token"]} if payload.get("refresh_token") else None
                upload_res = self.upload_to_youtube(
                    str(next_file),
                    override_meta=override_meta,
                    user_id=owner.id if owner else fresh.created_by,
                    oauth_override=oauth_ov,
                )
                done_iso = datetime.utcnow().isoformat() + "Z"
                if matched_slot:
                    ran_slots.add(matched_slot)

                updates = {
                    "last_upload_at": done_iso,
                    "today_upload_date": today_str,
                    "today_upload_count": uploaded_today + 1,
                    "last_slot_date": today_str if matched_slot else payload.get("last_slot_date", ""),
                    "last_slot_times": sorted(ran_slots) if matched_slot else payload.get("last_slot_times", []),
                }
                msg = f"[{fresh.title}] Berhasil upload '{next_file.name}' -> {upload_res.get('video_url', '')}"
                _save_state("success", msg, extra=updates)

                ActivityLogDAL(self.db).create_log(
                    log_type="youtube_upload",
                    message=msg,
                    user_id=owner.id if owner else fresh.created_by,
                    meta={"schedule_id": fresh.id, "file": next_file.name, "video_url": upload_res.get("video_url")}
                )
                return {"uploaded": True, "schedule_id": fresh.id, "profile": fresh.title, "file": next_file.name, **upload_res}
            except Exception as exc:
                err_msg = f"[{fresh.title}] Gagal upload '{next_file.name}': {exc}"
                _save_state("error", err_msg)
                return {"uploaded": False, "schedule_id": fresh.id, "error": err_msg}
        finally:
            _SCHEDULER_RUN_LOCK.release()

    def run_all_schedulers(self, force: bool = False) -> Dict[str, Any]:
        """Menjalankan scheduler global (jika aktif) + seluruh profil YouTube di Smart Scheduler yang aktif."""
        global_res = self.run_scheduler_cycle(force=force)
        profiles = (
            self.db.query(Schedule)
            .filter((Schedule.type == "youtube") | (Schedule.action_type == "youtube_upload"))
            .order_by(Schedule.id.asc())
            .all()
        )
        profile_results: List[Dict[str, Any]] = []
        uploaded_files: List[str] = []
        errors: List[str] = []

        if global_res.get("uploaded"):
            uploaded_files.append(f"Global: {global_res.get('file')}")
        elif global_res.get("error"):
            errors.append(str(global_res.get("error")))

        for sc in profiles:
            if not force and not sc.enabled:
                continue
            r = self.run_schedule_profile(sc, force=force)
            profile_results.append(r)
            if r.get("uploaded"):
                uploaded_files.append(f"{sc.title}: {r.get('file')}")
            elif r.get("error"):
                errors.append(str(r.get("error")))

        return {
            "global": global_res,
            "profiles_count": len(profile_results),
            "uploaded": len(uploaded_files) > 0,
            "uploaded_files": uploaded_files,
            "errors": errors,
            "results": profile_results,
        }

    # =====================================================================
    # RIWAYAT & MANAJEMEN VIDEO
    # =====================================================================

    def list_all_uploads(self) -> List[YouTubeUpload]:
        """Daftar riwayat seluruh video YouTube."""
        return self.yt_dal.get_all_ordered()

    def record_uploaded_video(self, data: Dict[str, Any], user_id: Optional[int] = None) -> YouTubeUpload:
        """Mencatat video yang berhasil diunggah langsung dari browser."""
        return self.yt_dal.create_video_record(
            title=data.get('title', 'Video YouTube'),
            youtube_id=data.get('youtube_id'),
            description=data.get('description'),
            tags=data.get('tags'),
            category_id=str(data.get('category') or data.get('category_id') or '28'),
            privacy_status=data.get('privacy') or data.get('privacy_status') or 'unlisted',
            video_url=data.get('video_url'),
            file_name=data.get('file_name'),
            file_size=int(data.get('file_size') or 0),
            status=data.get('status') or 'completed',
            user_id=user_id
        )

    def delete_video(self, upload_id: int) -> bool:
        """Menghapus entri video dari riwayat."""
        return self.yt_dal.delete_upload(upload_id)

    # Backward compatibility
    def queue_upload(self, user_id: int, title: str, description: str, tags: str, privacy_status: str, category_id: str, video_id: Optional[int] = None) -> YouTubeUpload:
        return self.yt_dal.create_video_record(
            title=title,
            description=description,
            tags=tags,
            privacy_status=privacy_status,
            category_id=category_id,
            user_id=user_id,
            video_id=video_id,
            status="queued"
        )

    def simulate_publish(self, upload_id: int) -> YouTubeUpload:
        job = self.yt_dal.get_by_id(upload_id)
        if not job:
            raise ValueError("Tugas upload tidak ditemukan!")
        yt_id = uuid.uuid4().hex[:11]
        yt_url = f"https://youtu.be/{yt_id}"
        return self.yt_dal.update_progress(
            upload_id=upload_id,
            progress=100,
            status="completed",
            yt_url=yt_url,
            yt_id=yt_id
        )
