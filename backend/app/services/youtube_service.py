"""
YouTube Publisher Service (YouTubeService)
===========================================
Lapisan Logika Bisnis untuk YouTube Studio Suite:
- Pengelolaan Google OAuth2 Token (Auth URL, Exchange Code, Auto-Refresh Token)
- Protokol Resumable Upload ke YouTube Data API v3
- Pengaturan Template Judul, Deskripsi, Tag, & Kategori
- Antrean, Riwayat Video Terunggah, dan Penjadwalan
"""

import os
import re
import time
import uuid
import threading
import urllib.parse
from datetime import datetime, date, timedelta
from typing import List, Optional, Dict, Any, Set
from pathlib import Path
import requests
from sqlalchemy.orm import Session
from app.dal.youtube_dal import YouTubeDAL
from app.dal.video_dal import VideoDAL
from app.models.entities import YouTubeUpload

VIDEO_EXTENSIONS = {".mp4", ".mov", ".mkv", ".webm", ".avi", ".ts", ".flv"}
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
    'default_tags': 'project-you, video, vlog, tutorial, shorts, konten',
    'default_privacy': 'unlisted',
    'default_category': '28', # 28 = Science & Technology, 22 = People & Blogs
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
    'scheduler_last_run_at': '',
    'scheduler_last_upload_at': '',
    'scheduler_last_status': 'idle',
    'scheduler_last_message': '',
    'scheduler_last_slot_date': '',
    'scheduler_last_slot_times': ''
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
        if mask_secret and merged.get('access_token'):
            merged['access_token'] = '***'
        return merged

    def save_settings(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Menyimpan data pengaturan YouTube."""
        # Jangan simpan masking '***', rapikan spasi kredensial OAuth
        filtered = {}
        cred_updated = False
        for k, v in data.items():
            if k == 'access_token' and v == '***':
                continue
            if k in ('client_id', 'client_secret', 'refresh_token') and isinstance(v, str):
                filtered[k] = v.strip()
                cred_updated = True
            else:
                filtered[k] = v
        if cred_updated:
            filtered['last_refresh_error'] = ''
        self.yt_dal.set_settings(filtered)
        return {"success": True, "message": "Pengaturan YouTube berhasil disimpan!"}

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
            self.yt_dal.set_settings({'last_refresh_error': err_msg})
            raise ValueError(f"Gagal refresh token Google: {err_msg}")

        data = res.json()
        new_token = data.get('access_token')
        if not new_token:
            err_msg = "Google OAuth tidak mengembalikan access_token baru."
            self.yt_dal.set_settings({'last_refresh_error': err_msg})
            raise ValueError(err_msg)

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
    # YOUTUBE UPLOAD (RESUMABLE PROTOCOL)
    # =====================================================================

    def upload_to_youtube(
        self,
        file_path: str,
        override_meta: Optional[Dict[str, Any]] = None,
        user_id: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Mengunggah file video ke YouTube menggunakan protokol Resumable Upload resmi Google.
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File video tidak ditemukan di: {file_path}")

        override_meta = override_meta or {}
        settings = self.yt_dal.get_all_settings()

        # Dapatkan token aktif
        token_info = self.refresh_access_token()
        token = token_info.get('access_token')
        if not token:
            raise ValueError("Token Google OAuth tidak tersedia. Konfigurasi kredensial di tab Pengaturan.")

        file_stat = os.stat(file_path)
        file_size = file_stat.st_size
        file_name = Path(file_path).name
        base_name = Path(file_path).stem
        clean_title = base_name.replace('_', ' ').replace('-', ' ').strip()
        today_str = date.today().isoformat()

        # Format title & description
        title_fmt = override_meta.get('title') or settings.get('default_title_format') or '{filename}'
        title = title_fmt.replace('{filename}', clean_title).replace('{date}', today_str)

        desc_fmt = override_meta.get('description') or settings.get('default_description') or ''
        description = desc_fmt.replace('{filename}', clean_title).replace('{date}', today_str)

        tags_raw = override_meta.get('tags') or settings.get('default_tags') or ''
        tags = [t.strip() for t in tags_raw.split(',') if t.strip()]

        privacy = override_meta.get('privacy') or settings.get('default_privacy') or 'unlisted'
        category = str(override_meta.get('category') or settings.get('default_category') or '28')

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
            refreshed = self.refresh_access_token(force=True)
            new_token = refreshed.get('access_token')
            if not new_token:
                raise ValueError(refreshed.get('warning') or "Token Google OAuth kedaluwarsa dan gagal diperbarui.")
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

        return {
            "id": record.id,
            "youtube_id": yt_id,
            "title": title,
            "video_url": video_url,
            "file_name": file_name,
            "file_size": file_size,
            "status": "completed",
            "created_at": record.created_at.isoformat() if record.created_at else None
        }

    # =====================================================================
    # AUTO-UPLOAD SCHEDULER ENGINE
    # =====================================================================

    def _get_local_now(self, settings: Dict[str, str]) -> datetime:
        """Mengambil waktu lokal berdasarkan offset zona waktu (default UTC+7 / WIB)."""
        try:
            offset_hours = int(settings.get('scheduler_timezone_offset', '7') or '7')
        except ValueError:
            offset_hours = 7
        return datetime.utcnow() + timedelta(hours=offset_hours)

    def _parse_upload_times(self, settings: Dict[str, str]) -> List[str]:
        """Mengurai daftar jam upload berformat HH:MM (unik dan terurut)."""
        raw = settings.get('scheduler_upload_times', '').strip()
        if not raw:
            candidates = [settings.get('scheduler_time_1', ''), settings.get('scheduler_time_2', '')]
            raw = ",".join(c for c in candidates if c)

        valid_times: Set[str] = set()
        for token in raw.split(','):
            t = token.strip()
            if re.match(r'^([01]?\d|2[0-3]):[0-5]\d$', t):
                hh, mm = t.split(':')
                valid_times.add(f"{int(hh):02d}:{int(mm):02d}")
        return sorted(valid_times)

    def _parse_active_weekdays(self, settings: Dict[str, str]) -> Set[int]:
        """Mengurai hari aktif ke set indeks weekday Python (0=Senin .. 6=Minggu)."""
        raw = settings.get('scheduler_active_days', 'Mon,Tue,Wed,Thu,Fri')
        result: Set[int] = set()
        for token in raw.split(','):
            key = token.strip().lower()
            if key in _DAY_KEY_TO_WEEKDAY:
                result.add(_DAY_KEY_TO_WEEKDAY[key])
        return result

    def get_uploaded_filenames(self) -> Set[str]:
        """Daftar nama file yang sudah sukses diupload ke YouTube agar tidak terupload ganda."""
        rows = (
            self.db.query(YouTubeUpload.file_name)
            .filter(YouTubeUpload.status.in_(["completed", "published"]))
            .all()
        )
        return {r[0] for r in rows if r[0]}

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

    def get_scheduler_status(self) -> Dict[str, Any]:
        """Mengembalikan status live Auto-Upload Scheduler untuk ditampilkan di UI."""
        settings = self.get_settings(mask_secret=True)
        local_now = self._get_local_now(settings)
        uploaded_today = self.count_uploads_today(settings)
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
            "upload_times": self._parse_upload_times(settings),
            "active_days": [d.strip() for d in settings.get('scheduler_active_days', '').split(',') if d.strip()],
            "interval_minutes": int(settings.get('scheduler_interval_minutes', '30') or '30'),
            "daily_limit": settings.get('scheduler_daily_limit', 'unlimited') or 'unlimited',
            "timezone_offset": settings.get('scheduler_timezone_offset', '7') or '7',
            "uploaded_today": uploaded_today,
            "last_run_at": settings.get('scheduler_last_run_at', ''),
            "last_upload_at": settings.get('scheduler_last_upload_at', ''),
            "next_schedule_info": self._compute_next_schedule_info(settings, local_now),
        }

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

            # Cari video yang belum terupload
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
            if mode == 'time':
                mode = 'specific_days'

            matched_slot: Optional[str] = None
            today_str = local_now.strftime("%Y-%m-%d")
            ran_slots = set()
            if settings.get('scheduler_last_slot_date') == today_str:
                ran_slots = {s.strip() for s in settings.get('scheduler_last_slot_times', '').split(',') if s.strip()}

            if not force:
                if mode == 'specific_days':
                    active_days = self._parse_active_weekdays(settings)
                    if local_now.weekday() not in active_days:
                        msg = "Menunggu hari aktif yang dipilih."
                        self.yt_dal.set_settings({'scheduler_last_status': 'waiting_schedule', 'scheduler_last_message': msg})
                        return {"skipped": True, "reason": "inactive_day", "message": msg}

                    upload_times = self._parse_upload_times(settings)
                    if not upload_times:
                        msg = "Belum ada jam upload yang dipilih pada mode Hari & Jam Tertentu."
                        self.yt_dal.set_settings({'scheduler_last_status': 'waiting_schedule', 'scheduler_last_message': msg})
                        return {"skipped": True, "reason": "no_upload_times", "message": msg}

                    now_mins = local_now.hour * 60 + local_now.minute
                    for slot in upload_times:
                        if slot in ran_slots:
                            continue
                        sh, sm = map(int, slot.split(':'))
                        slot_mins = sh * 60 + sm
                        # Toleransi 15 menit setelah jam jadwal agar tick 1 menit tidak terlewat
                        if 0 <= (now_mins - slot_mins) <= 14:
                            matched_slot = slot
                            break

                    if not matched_slot:
                        msg = f"Menunggu jam upload berikutnya ({', '.join(upload_times)} UTC+{settings.get('scheduler_timezone_offset', '7')}). {len(pending_files)} video antre."
                        self.yt_dal.set_settings({'scheduler_last_status': 'waiting_schedule', 'scheduler_last_message': msg})
                        return {"skipped": True, "reason": "waiting_time_slot", "message": msg}

                elif mode == 'periodically':
                    try:
                        interval_mins = max(1, int(settings.get('scheduler_interval_minutes', '30') or '30'))
                    except ValueError:
                        interval_mins = 30
                    last_up_str = settings.get('scheduler_last_upload_at', '').strip()
                    if last_up_str:
                        try:
                            last_up = datetime.fromisoformat(last_up_str.replace('Z', ''))
                            elapsed_mins = (datetime.utcnow() - last_up).total_seconds() / 60.0
                            if elapsed_mins < interval_mins:
                                rem = max(1, int(round(interval_mins - elapsed_mins)))
                                msg = f"Menunggu interval berkala ({rem} menit lagi). {len(pending_files)} video antre."
                                self.yt_dal.set_settings({'scheduler_last_status': 'waiting_schedule', 'scheduler_last_message': msg})
                                return {"skipped": True, "reason": "waiting_interval", "message": msg}
                        except ValueError:
                            pass

            # Eksekusi upload video berikutnya
            next_file = pending_files[0]
            self.yt_dal.set_settings({
                'scheduler_last_status': 'uploading',
                'scheduler_last_message': f"Sedang mengupload '{next_file.name}' ke YouTube..."
            })

            try:
                upload_res = self.upload_to_youtube(str(next_file))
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
