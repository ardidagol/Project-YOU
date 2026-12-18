"""
Home Control, Scenes, Schedules & Activity Logs Controller
==========================================================
Menyediakan REST API endpoint untuk:
- Kontrol perangkat Smart Home (/devices)
- Eksekusi & Manajemen Preset Suasana (/scenes)
- Riwayat Aktivitas & Audit Trail (/activity-logs)
- Smart Scheduler Penjadwalan (/schedules)
"""

from typing import List, Dict, Any, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.services.home_control_service import HomeControlService
from app.dal.schedule_dal import ScheduleDAL, ActivityLogDAL

router = APIRouter(
    tags=["Smart Home, Scenes & Scheduler"],
    dependencies=[Depends(get_current_user)]
)

# ── Pydantic Request Models ──────────────────────────────────────

class DeviceCreateRequest(BaseModel):
    id: Optional[str] = None
    name: str
    room: str
    type: Optional[str] = "light"
    state: Optional[bool] = False
    brightness: Optional[int] = 100
    color: Optional[str] = "#ffffff"
    temperature: Optional[float] = 0.0
    ip_address: Optional[str] = None
    icon: Optional[str] = "Lightbulb"

class DevicePatchRequest(BaseModel):
    name: Optional[str] = None
    state: Optional[bool] = None
    brightness: Optional[int] = None
    color: Optional[str] = None
    temperature: Optional[float] = None
    room: Optional[str] = None
    type: Optional[str] = None
    icon: Optional[str] = None

class SceneCreateRequest(BaseModel):
    id: Optional[str] = None
    name: str
    icon: Optional[str] = "Sparkles"
    color: Optional[str] = "#6366f1"
    description: Optional[str] = None
    device_actions: Optional[List[Dict[str, Any]]] = []

class ActivityLogCreateRequest(BaseModel):
    type: Optional[str] = "activity"
    message: Optional[str] = None
    title: Optional[str] = None
    device_id: Optional[str] = None
    deviceId: Optional[str] = None
    category: Optional[str] = None
    source: Optional[str] = None
    status: Optional[str] = None
    meta: Optional[Dict[str, Any]] = None

class ScheduleCreateUpdateRequest(BaseModel):
    title: str
    type: Optional[str] = "home"
    description: Optional[str] = ""
    cron: Optional[str] = None
    scheduled_at: Optional[str] = None
    recurrence: Optional[str] = "once"
    days: Optional[List[str]] = []
    action_type: Optional[str] = "scene"
    action_payload: Optional[Dict[str, Any]] = {}
    enabled: Optional[bool] = True

class SchedulePatchRequest(BaseModel):
    title: Optional[str] = None
    type: Optional[str] = None
    description: Optional[str] = None
    cron: Optional[str] = None
    scheduled_at: Optional[str] = None
    recurrence: Optional[str] = None
    days: Optional[List[str]] = None
    action_type: Optional[str] = None
    action_payload: Optional[Dict[str, Any]] = None
    enabled: Optional[bool] = None

# ── 1. SMART DEVICES ─────────────────────────────────────────────

@router.get("/devices", summary="Ambil Daftar Perangkat Smart Home")
def get_devices(db: Session = Depends(get_db)):
    svc = HomeControlService(db)
    devices = svc.get_devices()
    return [
        {
            "id": d.id,
            "name": d.name,
            "room": d.room,
            "type": d.type,
            "state": bool(d.state),
            "brightness": d.brightness,
            "color": d.color,
            "temperature": d.temperature,
            "ip_address": d.ip_address,
            "icon": d.icon,
            "created_at": d.created_at.isoformat() if d.created_at else None,
            "updated_at": d.updated_at.isoformat() if d.updated_at else None
        }
        for d in devices
    ]

@router.post("/devices", summary="Tambah / Perbarui Perangkat")
def create_device(payload: DeviceCreateRequest, db: Session = Depends(get_db)):
    svc = HomeControlService(db)
    data = payload.model_dump()
    if not data.get("id"):
        import time
        data["id"] = f"dev_{int(time.time() * 1000)}"
    dev = svc.create_device(data)
    return {"id": dev.id, **data}

@router.patch("/devices/{device_id}", summary="Perbarui Status Perangkat (Toggle / Dimmer / Suhu)")
def patch_device(device_id: str, payload: DevicePatchRequest, db: Session = Depends(get_db)):
    svc = HomeControlService(db)
    patch_data = {k: v for k, v in payload.model_dump().items() if v is not None}
    dev = svc.update_device(device_id, patch_data)
    if not dev:
        raise HTTPException(status_code=404, detail="Perangkat tidak ditemukan")
    return {
        "id": dev.id,
        "name": dev.name,
        "room": dev.room,
        "type": dev.type,
        "state": bool(dev.state),
        "brightness": dev.brightness,
        "color": dev.color,
        "temperature": dev.temperature,
        "icon": dev.icon,
        "updated_at": dev.updated_at.isoformat() if dev.updated_at else None
    }

@router.delete("/devices/{device_id}", summary="Hapus Perangkat")
def delete_device(device_id: str, db: Session = Depends(get_db)):
    svc = HomeControlService(db)
    if not svc.delete_device(device_id):
        raise HTTPException(status_code=404, detail="Perangkat tidak ditemukan")
    return {"success": True}

# ── 2. SCENES ────────────────────────────────────────────────────

@router.get("/scenes", summary="Ambil Daftar Scene")
def get_scenes(db: Session = Depends(get_db)):
    svc = HomeControlService(db)
    scenes = svc.get_scenes()
    return [
        {
            "id": s.id,
            "name": s.name,
            "icon": s.icon,
            "color": s.color,
            "description": s.description,
            "device_actions": s.device_actions or [],
            "created_at": s.created_at.isoformat() if s.created_at else None
        }
        for s in scenes
    ]

@router.post("/scenes", summary="Tambah / Perbarui Scene")
def create_scene(payload: SceneCreateRequest, db: Session = Depends(get_db)):
    svc = HomeControlService(db)
    data = payload.model_dump()
    if not data.get("id"):
        import time
        data["id"] = f"scene_{int(time.time() * 1000)}"
    scene = svc.create_scene(data)
    return {"id": scene.id, **data}

@router.post("/scenes/{scene_id}/activate", summary="Aktifkan Preset Scene")
def activate_scene(scene_id: str, db: Session = Depends(get_db)):
    svc = HomeControlService(db)
    try:
        return svc.activate_scene(scene_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.delete("/scenes/{scene_id}", summary="Hapus Scene")
def delete_scene(scene_id: str, db: Session = Depends(get_db)):
    svc = HomeControlService(db)
    if not svc.delete_scene(scene_id):
        raise HTTPException(status_code=404, detail="Scene tidak ditemukan")
    return {"success": True}

# ── 3. ACTIVITY LOGS ─────────────────────────────────────────────

@router.get("/activity-logs", summary="Riwayat Aktivitas Sistem")
def get_activity_logs(
    limit: int = Query(50, ge=1, le=200),
    type: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    dal = ActivityLogDAL(db)
    logs = dal.get_logs(limit=limit, log_type=type)
    return [
        {
            "id": l.id,
            "type": l.type,
            "message": l.message,
            "device_id": l.device_id,
            "user_id": l.user_id,
            "meta": l.meta or {},
            "created_at": l.created_at.isoformat() if l.created_at else None
        }
        for l in logs
    ]

@router.post("/activity-logs", summary="Catat Aktivitas Baru")
def create_activity_log(payload: ActivityLogCreateRequest, db: Session = Depends(get_db)):
    dal = ActivityLogDAL(db)
    msg = payload.message or payload.title or "Aktivitas Teras Studio"
    log_type = payload.type or (payload.category.lower() if payload.category else "activity")
    dev_id = payload.device_id or payload.deviceId
    meta = {
        "category": payload.category or "Aktivitas",
        "source": payload.source or "Project YOU App",
        "status": payload.status or "info",
        **(payload.meta or {})
    }
    log = dal.create_log(log_type, msg, device_id=dev_id, meta=meta)
    return {
        "id": log.id,
        "type": log.type,
        "message": log.message,
        "device_id": log.device_id,
        "meta": log.meta,
        "created_at": log.created_at.isoformat() if log.created_at else None
    }

# ── 4. SCHEDULES ─────────────────────────────────────────────────

@router.get("/schedules", summary="Daftar Jadwal Penjadwalan")
def get_schedules(db: Session = Depends(get_db)):
    dal = ScheduleDAL(db)
    schedules = dal.get_all()
    return [
        {
            "id": s.id,
            "title": s.title,
            "type": s.type,
            "description": s.description,
            "cron": s.cron,
            "scheduled_at": s.scheduled_at.isoformat() if s.scheduled_at else None,
            "recurrence": s.recurrence,
            "days": s.days or [],
            "action_type": s.action_type,
            "action_payload": (
                {**s.action_payload, "refresh_token": "__KEEP__"}
                if isinstance(s.action_payload, dict) and s.action_payload.get("refresh_token")
                else (s.action_payload or {})
            ),
            "enabled": bool(s.enabled),
            "last_run": s.last_run.isoformat() if s.last_run else None,
            "next_run": s.next_run.isoformat() if s.next_run else None,
            "created_at": s.created_at.isoformat() if s.created_at else None
        }
        for s in schedules
    ]

@router.post("/schedules", summary="Buat Jadwal Baru")
def create_schedule(payload: ScheduleCreateUpdateRequest, db: Session = Depends(get_db)):
    dal = ScheduleDAL(db)
    data = payload.model_dump()
    sc = dal.create(data)
    return {"id": sc.id, **data}

def _apply_schedule_update(schedule_id: int, payload: SchedulePatchRequest, db: Session) -> Dict[str, Any]:
    dal = ScheduleDAL(db)
    existing = dal.get_by_id(schedule_id)
    if not existing:
        raise HTTPException(status_code=404, detail="Jadwal tidak ditemukan")
    data = payload.model_dump(exclude_unset=True)
    if (
        isinstance(data.get("action_payload"), dict)
        and isinstance(existing.action_payload, dict)
        and data["action_payload"].get("refresh_token") == "__KEEP__"
    ):
        data["action_payload"] = {
            **data["action_payload"],
            "refresh_token": existing.action_payload.get("refresh_token", "")
        }
    updated = dal.update(schedule_id, data)
    return {"success": True, "id": schedule_id, "enabled": bool(updated.enabled) if updated else False}

@router.put("/schedules/{schedule_id}", summary="Perbarui Jadwal")
def update_schedule(schedule_id: int, payload: SchedulePatchRequest, db: Session = Depends(get_db)):
    return _apply_schedule_update(schedule_id, payload, db)

@router.patch("/schedules/{schedule_id}", summary="Perbarui Sebagian / Toggle Jadwal")
def patch_schedule(schedule_id: int, payload: SchedulePatchRequest, db: Session = Depends(get_db)):
    return _apply_schedule_update(schedule_id, payload, db)

@router.delete("/schedules/{schedule_id}", summary="Hapus Jadwal")
def delete_schedule(schedule_id: int, db: Session = Depends(get_db)):
    dal = ScheduleDAL(db)
    if not dal.delete(schedule_id):
        raise HTTPException(status_code=404, detail="Jadwal tidak ditemukan")
    return {"success": True}

@router.post("/schedules/{schedule_id}/run", summary="Jalankan Jadwal Sekarang")
def run_schedule_now(schedule_id: int, db: Session = Depends(get_db)):
    dal = ScheduleDAL(db)
    sc = dal.get_by_id(schedule_id)
    if not sc:
        raise HTTPException(status_code=404, detail="Jadwal tidak ditemukan")

    if sc.type == "youtube" or sc.action_type == "youtube_upload":
        from app.services.youtube_service import YouTubeService
        res = YouTubeService(db).run_schedule_profile(sc, force=True)
        if res.get("error"):
            raise HTTPException(status_code=400, detail=res["error"])
        if res.get("skipped") and res.get("reason") in ("no_folder", "invalid_folder", "no_oauth"):
            raise HTTPException(status_code=400, detail=res.get("message", "Profil YouTube belum siap dijalankan."))
        msg = res.get("message") or (
            f"Jadwal YouTube '{sc.title}' berhasil mengupload '{res.get('file')}'!"
            if res.get("uploaded")
            else f"Jadwal YouTube '{sc.title}' selesai dicek."
        )
        return {
            "success": True,
            "message": msg,
            "id": schedule_id,
            **res,
        }

    from datetime import datetime
    now = datetime.utcnow()
    dal.update(schedule_id, {"last_run": now})

    log_dal = ActivityLogDAL(db)
    log_dal.create_log(
        log_type="schedule",
        message=f"Jadwal '{sc.title}' dieksekusi secara manual sekarang.",
        meta={"schedule_id": schedule_id, "action_type": sc.action_type, "type": sc.type}
    )

    return {
        "success": True,
        "message": f"Jadwal '{sc.title}' berhasil dieksekusi!",
        "id": schedule_id,
        "last_run": now.isoformat()
    }
