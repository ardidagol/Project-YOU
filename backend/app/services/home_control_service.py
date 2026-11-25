"""
Home Control Service (HomeControlService)
=========================================
Logika Bisnis untuk Smart Home Control & Otomasi Scene.
"""

from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from app.dal.device_dal import DeviceDAL, SceneDAL
from app.dal.schedule_dal import ActivityLogDAL
from app.models.entities import SmartDevice, Scene, ActivityLog

class HomeControlService:
    def __init__(self, db: Session):
        self.db = db
        self.device_dal = DeviceDAL(db)
        self.scene_dal = SceneDAL(db)
        self.log_dal = ActivityLogDAL(db)

    def get_devices(self) -> List[SmartDevice]:
        return self.device_dal.get_all()

    def update_device(self, device_id: str, patch_data: Dict[str, Any]) -> Optional[SmartDevice]:
        dev = self.device_dal.update_patch(device_id, patch_data)
        if dev:
            msg = f"Perangkat '{dev.name}' diperbarui: " + ", ".join(f"{k}={v}" for k, v in patch_data.items() if k != "updated_at")
            self.log_dal.create_log("device", msg, device_id=dev.id)
        return dev

    def create_device(self, data: Dict[str, Any]) -> SmartDevice:
        dev = self.device_dal.create_or_update(data)
        self.log_dal.create_log("device", f"Perangkat baru '{dev.name}' didaftarkan", device_id=dev.id)
        return dev

    def delete_device(self, device_id: str) -> bool:
        return self.device_dal.delete(device_id)

    def get_scenes(self) -> List[Scene]:
        return self.scene_dal.get_all()

    def create_scene(self, data: Dict[str, Any]) -> Scene:
        return self.scene_dal.create_or_update(data)

    def delete_scene(self, scene_id: str) -> bool:
        return self.scene_dal.delete(scene_id)

    def activate_scene(self, scene_id: str) -> Dict[str, Any]:
        scene = self.scene_dal.get_by_id(scene_id)
        if not scene:
            raise ValueError("Scene tidak ditemukan")

        actions = scene.device_actions or []
        applied_count = 0

        for action in actions:
            dev_id = action.get("deviceId") or action.get("device_id")
            if not dev_id:
                continue

            patch_data = {}
            if "state" in action:
                patch_data["state"] = bool(action["state"])
            if "brightness" in action:
                patch_data["brightness"] = int(action["brightness"])
            if "color" in action:
                patch_data["color"] = str(action["color"])
            if "temperature" in action:
                patch_data["temperature"] = float(action["temperature"])

            if patch_data:
                self.device_dal.update_patch(dev_id, patch_data)
                applied_count += 1

        self.log_dal.create_log("scene", f"Scene '{scene.name}' diaktifkan ({applied_count} perangkat diterapkan)")
        return {
            "success": True,
            "scene": scene.name,
            "actionsApplied": applied_count
        }
