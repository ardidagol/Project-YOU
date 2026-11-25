"""
YouTube Upload & Settings Data Access Layer (YouTubeDAL)
=========================================================
Mengatur akses database untuk antrean upload, riwayat publikasi YouTube,
dan pengaturan OAuth / konfigurasi scheduler.
"""

from typing import List, Optional, Dict, Any
from datetime import datetime
from sqlalchemy.orm import Session
from app.dal.base_dal import BaseDAL
from app.models.entities import YouTubeUpload, YouTubeSetting

class YouTubeDAL(BaseDAL[YouTubeUpload]):
    def __init__(self, db: Session):
        super().__init__(YouTubeUpload, db)

    # =====================================================================
    # YOUTUBE SETTINGS (KEY-VALUE)
    # =====================================================================

    def get_setting(self, key: str) -> Optional[str]:
        """Mengambil satu nilai pengaturan berdasarkan key."""
        setting = self.db.query(YouTubeSetting).filter(YouTubeSetting.key == key).first()
        return setting.value if setting else None

    def get_all_settings(self) -> Dict[str, str]:
        """Mengambil seluruh data key-value pengaturan YouTube."""
        rows = self.db.query(YouTubeSetting).all()
        return {r.key: (r.value or '') for r in rows}

    def set_setting(self, key: str, val: Any) -> YouTubeSetting:
        """Menyimpan atau memperbarui satu nilai pengaturan."""
        str_val = str(val) if val is not None else ''
        setting = self.db.query(YouTubeSetting).filter(YouTubeSetting.key == key).first()
        if setting:
            setting.value = str_val
        else:
            setting = YouTubeSetting(key=key, value=str_val)
            self.db.add(setting)
        self.db.commit()
        return setting

    def set_settings(self, settings_dict: Dict[str, Any]) -> None:
        """Menyimpan banyak key-value pengaturan sekaligus."""
        for k, v in settings_dict.items():
            str_val = str(v) if v is not None else ''
            setting = self.db.query(YouTubeSetting).filter(YouTubeSetting.key == k).first()
            if setting:
                setting.value = str_val
            else:
                self.db.add(YouTubeSetting(key=k, value=str_val))
        self.db.commit()

    # =====================================================================
    # YOUTUBE UPLOADS & VIDEOS HISTORY
    # =====================================================================

    def get_by_user(self, user_id: int) -> List[YouTubeUpload]:
        """Mengambil daftar antrean upload YouTube milik user."""
        return self.db.query(YouTubeUpload).filter(YouTubeUpload.user_id == user_id).order_by(YouTubeUpload.created_at.desc()).all()

    def get_all_ordered(self, limit: int = 100) -> List[YouTubeUpload]:
        """Mengambil seluruh data riwayat dan antrean video YouTube terbaru."""
        return self.db.query(YouTubeUpload).order_by(YouTubeUpload.created_at.desc()).limit(limit).all()

    def create_video_record(
        self,
        title: str,
        youtube_id: Optional[str] = None,
        description: Optional[str] = None,
        tags: Optional[str] = None,
        category_id: str = "28",
        privacy_status: str = "unlisted",
        video_url: Optional[str] = None,
        file_name: Optional[str] = None,
        file_size: int = 0,
        status: str = "completed",
        user_id: Optional[int] = None,
        video_id: Optional[int] = None
    ) -> YouTubeUpload:
        """Membuat entri riwayat video yang baru diupload."""
        record = YouTubeUpload(
            title=title,
            youtube_id=youtube_id,
            description=description,
            tags=tags,
            category_id=category_id,
            privacy_status=privacy_status,
            youtube_url=video_url or (f"https://youtu.be/{youtube_id}" if youtube_id else None),
            file_name=file_name,
            file_size=file_size,
            status=status,
            progress_percentage=100 if status in ["completed", "published"] else 0,
            user_id=user_id,
            video_id=video_id,
            created_at=datetime.utcnow()
        )
        self.db.add(record)
        self.db.commit()
        self.db.refresh(record)
        return record

    def update_progress(
        self,
        upload_id: int,
        progress: int,
        status: str,
        yt_url: Optional[str] = None,
        yt_id: Optional[str] = None,
        error_msg: Optional[str] = None
    ) -> Optional[YouTubeUpload]:
        """Mengupdate status & persentase upload."""
        job = self.get_by_id(upload_id)
        if job:
            job.progress_percentage = progress
            job.status = status
            if yt_url:
                job.youtube_url = yt_url
            if yt_id:
                job.youtube_id = yt_id
            if error_msg is not None:
                job.error_message = error_msg
            self.db.commit()
            self.db.refresh(job)
        return job

    def delete_upload(self, upload_id: int) -> bool:
        """Menghapus entri video dari database."""
        job = self.get_by_id(upload_id)
        if job:
            self.db.delete(job)
            self.db.commit()
            return True
        return False
