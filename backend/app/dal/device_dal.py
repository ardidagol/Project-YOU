"""
Device & Scene Data Access Layer (DeviceDAL, SceneDAL)
======================================================
Mengelola interaksi database untuk Smart Device dan Scene Konfigurasi.
"""

from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from app.models.entities import SmartDevice, Scene

class DeviceDAL:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, device_id: str) -> Optional[SmartDevice]:
        return self.db.query(SmartDevice).filter(SmartDevice.id == device_id).first()

    def get_all(self) -> List[SmartDevice]:
        return self.db.query(SmartDevice).order_by(SmartDevice.room, SmartDevice.name).all()

    def create_or_update(self, data: Dict[str, Any]) -> SmartDevice:
        device_id = data.get("id")
        dev = self.get_by_id(device_id) if device_id else None
        if not dev:
            dev = SmartDevice(**data)
            self.db.add(dev)
        else:
            for k, v in data.items():
                if hasattr(dev, k) and v is not None:
                    setattr(dev, k, v)
        self.db.commit()
        self.db.refresh(dev)
        return dev

    def update_patch(self, device_id: str, patch_data: Dict[str, Any]) -> Optional[SmartDevice]:
        dev = self.get_by_id(device_id)
        if not dev:
            return None
        for k, v in patch_data.items():
            if hasattr(dev, k) and v is not None:
                setattr(dev, k, v)
        self.db.commit()
        self.db.refresh(dev)
        return dev

    def delete(self, device_id: str) -> bool:
        dev = self.get_by_id(device_id)
        if dev:
            self.db.delete(dev)
            self.db.commit()
            return True
        return False

class SceneDAL:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, scene_id: str) -> Optional[Scene]:
        return self.db.query(Scene).filter(Scene.id == scene_id).first()

    def get_all(self) -> List[Scene]:
        return self.db.query(Scene).order_by(Scene.name).all()

    def create_or_update(self, data: Dict[str, Any]) -> Scene:
        scene_id = data.get("id")
        sc = self.get_by_id(scene_id) if scene_id else None
        if not sc:
            sc = Scene(**data)
            self.db.add(sc)
        else:
            for k, v in data.items():
                if hasattr(sc, k) and v is not None:
                    setattr(sc, k, v)
        self.db.commit()
        self.db.refresh(sc)
        return sc

    def delete(self, scene_id: str) -> bool:
        sc = self.get_by_id(scene_id)
        if sc:
            self.db.delete(sc)
            self.db.commit()
            return True
        return False
