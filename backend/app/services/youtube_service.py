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
import time
import uuid
import urllib.parse
from datetime import datetime, date
from typing import List, Optional, Dict, Any
from pathlib import Path
import requests
from sqlalchemy.orm import Session
from app.dal.youtube_dal import YouTubeDAL
from app.dal.video_dal import VideoDAL
from app.models.entities import YouTubeUpload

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
    'scheduler_mode': 'time',
    'scheduler_frequency': '1',
    'scheduler_time_1': '17:00',
    'scheduler_time_2': '12:00',
    'scheduler_daily_limit': '2',
    'scheduler_active_days': '1,2,3,4,5'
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
