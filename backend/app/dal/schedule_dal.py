"""
Schedule & ActivityLog Data Access Layer (ScheduleDAL, ActivityLogDAL)
=====================================================================
"""

from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from app.models.entities import Schedule, ActivityLog

class ScheduleDAL:
    def __init__(self, db: Session):
        self.db = db

    def get_all(self) -> List[Schedule]:
        return self.db.query(Schedule).order_by(Schedule.created_at.desc()).all()

    def get_by_id(self, schedule_id: int) -> Optional[Schedule]:
        return self.db.query(Schedule).filter(Schedule.id == schedule_id).first()

    def create(self, data: Dict[str, Any]) -> Schedule:
        sc = Schedule(**data)
        self.db.add(sc)
        self.db.commit()
        self.db.refresh(sc)
        return sc

    def update(self, schedule_id: int, data: Dict[str, Any]) -> Optional[Schedule]:
        sc = self.get_by_id(schedule_id)
        if not sc:
            return None
        for k, v in data.items():
            if hasattr(sc, k) and v is not None:
                setattr(sc, k, v)
        self.db.commit()
        self.db.refresh(sc)
        return sc

    def delete(self, schedule_id: int) -> bool:
        sc = self.get_by_id(schedule_id)
        if sc:
            self.db.delete(sc)
            self.db.commit()
            return True
        return False

class ActivityLogDAL:
    def __init__(self, db: Session):
        self.db = db

    def get_logs(self, limit: int = 50, log_type: Optional[str] = None) -> List[ActivityLog]:
        q = self.db.query(ActivityLog)
        if log_type:
            q = q.filter(ActivityLog.type == log_type)
        return q.order_by(ActivityLog.created_at.desc()).limit(limit).all()

    def create_log(self, log_type: str, message: str, device_id: Optional[str] = None, user_id: Optional[int] = None, meta: Optional[Dict[str, Any]] = None) -> ActivityLog:
        item = ActivityLog(
            type=log_type,
            message=message,
            device_id=device_id,
            user_id=user_id,
            meta=meta or {}
        )
        self.db.add(item)
        self.db.commit()
        self.db.refresh(item)
        return item
