"""
Video Data Access Layer (VideoDAL)
==================================
Mengatur query database untuk Video dan Video Clips (AI Highlights).
"""

from typing import List, Optional
from sqlalchemy.orm import Session
from app.dal.base_dal import BaseDAL
from app.models.entities import Video, VideoClip

class VideoDAL(BaseDAL[Video]):
    def __init__(self, db: Session):
        super().__init__(Video, db)

    def get_by_user(self, user_id: int) -> List[Video]:
        """Mengambil semua video milik pengguna tertentu."""
        return self.db.query(Video).filter(Video.user_id == user_id).order_by(Video.created_at.desc()).all()

    def get_all_with_owner(self) -> List[Video]:
        """Mengambil seluruh video berserta data relasi pemiliknya."""
        return self.db.query(Video).order_by(Video.created_at.desc()).all()

    def create_clip(self, clip: VideoClip) -> VideoClip:
        """Menyimpan potongan klip video / hasil AI clipper ke database."""
        self.db.add(clip)
        self.db.commit()
        self.db.refresh(clip)
        return clip

    def get_clips_by_video(self, video_id: int) -> List[VideoClip]:
        """Mengambil seluruh cuplikan klip yang berasal dari suatu video."""
        return self.db.query(VideoClip).filter(VideoClip.video_id == video_id).order_by(VideoClip.start_time.asc()).all()

    def get_all_clips(self) -> List[VideoClip]:
        """Mengambil semua hasil AI clips yang ada di sistem."""
        return self.db.query(VideoClip).order_by(VideoClip.created_at.desc()).all()
