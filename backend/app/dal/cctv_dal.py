"""
CCTV Data Access Layer (CCTVDAL)
================================
Mengatur query database kamera pengawas (CCTV) dan log aktivitas deteksi gerakan.
"""

from typing import List, Optional
from datetime import datetime
from sqlalchemy.orm import Session
from app.dal.base_dal import BaseDAL
from app.models.entities import CCTVCamera, CCTVEvent

class CCTVDAL(BaseDAL[CCTVCamera]):
    def __init__(self, db: Session):
        super().__init__(CCTVCamera, db)

    def log_event(self, camera_id: int, event_type: str, description: str, snapshot_path: Optional[str] = None) -> CCTVEvent:
        """Mencatat kejadian alarm / pergerakan CCTV."""
        event = CCTVEvent(
            camera_id=camera_id,
            event_type=event_type,
            description=description,
            snapshot_path=snapshot_path,
            created_at=datetime.utcnow()
        )
        self.db.add(event)
        
        # Update last motion waktu di kamera
        camera = self.get_by_id(camera_id)
        if camera:
            camera.last_motion_at = datetime.utcnow()
            
        self.db.commit()
        self.db.refresh(event)
        return event

    def get_recent_events(self, limit: int = 50) -> List[CCTVEvent]:
        """Mengambil daftar kejadian / alert deteksi gerak terbaru."""
        return self.db.query(CCTVEvent).order_by(CCTVEvent.created_at.desc()).limit(limit).all()
