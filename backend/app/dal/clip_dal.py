"""
Clip Job & Clip Data Access Layer (ClipDAL)
===========================================
"""

from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from app.models.entities import ClipJob, ClipItem

class ClipDAL:
    def __init__(self, db: Session):
        self.db = db

    def get_all_jobs(self, limit: int = 50) -> List[ClipJob]:
        return self.db.query(ClipJob).order_by(ClipJob.created_at.desc()).limit(limit).all()

    def get_job_by_id(self, job_id: int) -> Optional[ClipJob]:
        return self.db.query(ClipJob).filter(ClipJob.id == job_id).first()

    def create_job(self, data: Dict[str, Any]) -> ClipJob:
        job = ClipJob(**data)
        self.db.add(job)
        self.db.commit()
        self.db.refresh(job)
        return job

    def update_job(self, job_id: int, data: Dict[str, Any]) -> Optional[ClipJob]:
        job = self.get_job_by_id(job_id)
        if not job:
            return None
        for k, v in data.items():
            if hasattr(job, k) and v is not None:
                setattr(job, k, v)
        self.db.commit()
        self.db.refresh(job)
        return job

    def delete_job(self, job_id: int) -> bool:
        job = self.get_job_by_id(job_id)
        if job:
            self.db.delete(job)
            self.db.commit()
            return True
        return False

    def get_clips_by_job(self, job_id: int) -> List[ClipItem]:
        return self.db.query(ClipItem).filter(ClipItem.job_id == job_id).order_by(ClipItem.clip_index).all()

    def get_all_clips(self, job_id: Optional[int] = None) -> List[ClipItem]:
        q = self.db.query(ClipItem)
        if job_id:
            q = q.filter(ClipItem.job_id == job_id)
        return q.order_by(ClipItem.job_id, ClipItem.clip_index).all()

    def get_clip_by_id(self, clip_id: int) -> Optional[ClipItem]:
        return self.db.query(ClipItem).filter(ClipItem.id == clip_id).first()

    def create_clip(self, data: Dict[str, Any]) -> ClipItem:
        clip = ClipItem(**data)
        self.db.add(clip)
        self.db.commit()
        self.db.refresh(clip)
        return clip

    def mark_clip_uploaded(self, clip_id: int, youtube_id: str) -> Optional[ClipItem]:
        clip = self.get_clip_by_id(clip_id)
        if clip:
            clip.uploaded_to_youtube = True
            clip.youtube_id = youtube_id
            self.db.commit()
            self.db.refresh(clip)
        return clip
