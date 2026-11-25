"""
CCTV Monitor Controller (CCTVController)
========================================
Mengatur endpoint API untuk Manajemen CCTV Rumah, Aliran Video Live Stream (MJPEG),
Snapshot, Log Alarm Gerakan, dan Integrasi CCTV Eksternal (Web-based).
"""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse, Response
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.dependencies import require_permission, get_current_user
from app.services.cctv_service import CCTVService
from app.dal.external_cctv_dal import ExternalCCTVDAL
from app.models.entities import User, ExternalCCTV

router = APIRouter(prefix="/cctv", tags=["CCTV Monitor"])

class AddCameraRequest(BaseModel):
    name: str
    location: str
    stream_url: Optional[str] = None

class MotionAlertRequest(BaseModel):
    note: Optional[str] = "PIR Motion Detected"

@router.get("/cameras", summary="Daftar Seluruh Kamera CCTV")
def list_cameras(
    db: Session = Depends(get_db),
    _: User = Depends(require_permission("cctv:view"))
):
    """Mengambil status semua kamera pengawas di rumah."""
    service = CCTVService(db)
    cameras = service.list_cameras()
    return [
        {
            "id": c.id,
            "name": c.name,
            "location": c.location,
            "stream_url": c.stream_url,
            "resolution": c.resolution,
            "fps": c.fps,
            "status": c.status,
            "is_recording": c.is_recording,
            "motion_detection": c.motion_detection,
            "last_motion": c.last_motion_at.isoformat() if c.last_motion_at else None
        }
        for c in cameras
    ]

@router.post("/cameras", summary="Tambah Kamera CCTV Baru")
def add_camera(
    payload: AddCameraRequest,
    db: Session = Depends(get_db),
    _: User = Depends(require_permission("cctv:manage"))
):
    """Mendaftarkan kamera pengawas baru ke sistem."""
    service = CCTVService(db)
    cam = service.add_camera(payload.name, payload.location, payload.stream_url)
    return {"message": "Kamera berhasil ditambahkan!", "camera_id": cam.id}

@router.get("/{camera_id}/stream", summary="Live MJPEG Video Stream Kamera")
def stream_camera(camera_id: int, db: Session = Depends(get_db)):
    """
    Streaming video langsung (MJPEG) yang dapat dibuka di tag <img src="..."> browser.
    """
    service = CCTVService(db)
    return StreamingResponse(
        service.generate_mjpeg_stream(camera_id),
        media_type="multipart/x-mixed-replace; boundary=frame"
    )

@router.get("/{camera_id}/snapshot", summary="Ambil Foto Snapshot Kamera Saat Ini")
def take_snapshot(camera_id: int, db: Session = Depends(get_db)):
    """Menghasilkan satu frame gambar JPEG snapshot dari kamera."""
    service = CCTVService(db)
    cam = service.get_camera(camera_id)
    name = cam.name if cam else f"Camera #{camera_id}"
    loc = cam.location if cam else "Home"
    image_bytes = service.generate_frame_bytes(name, loc)
    return Response(content=image_bytes, media_type="image/jpeg")

@router.post("/{camera_id}/toggle-record", summary="Nyalakan / Matikan Perekaman")
def toggle_recording(
    camera_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_permission("cctv:manage"))
):
    """Mengubah status recording kamera."""
    service = CCTVService(db)
    try:
        cam = service.toggle_recording(camera_id)
        return {"message": "Status perekaman diperbarui!", "is_recording": cam.is_recording}
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

@router.post("/{camera_id}/trigger-alarm", summary="Simulasi Sensor Alarm Gerak")
def trigger_motion(
    camera_id: int,
    payload: MotionAlertRequest,
    db: Session = Depends(get_db),
    _: User = Depends(require_permission("cctv:manage"))
):
    """Memicu alarm pergerakan secara manual untuk pengujian."""
    service = CCTVService(db)
    try:
        event = service.trigger_motion_alert(camera_id, payload.note or "Gerakan Terdeteksi")
        return {
            "message": "Alarm gerakan berhasil dipicu!",
            "event_id": event.id,
            "snapshot_url": event.snapshot_path
        }
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

@router.get("/events", summary="Daftar Riwayat Kejadian / Alarm")
def list_events(
    db: Session = Depends(get_db),
    _: User = Depends(require_permission("cctv:view"))
):
    """Melihat log alarm dan deteksi gerakan pada kamera."""
    service = CCTVService(db)
    events = service.list_recent_events()
    return [
        {
            "id": e.id,
            "camera_name": e.camera.name if e.camera else "Kamera",
            "location": e.camera.location if e.camera else "-",
            "event_type": e.event_type,
            "description": e.description,
            "snapshot_url": e.snapshot_path,
            "timestamp": e.created_at.isoformat() if e.created_at else None
        }
        for e in events
    ]



# =========================================================================
# EXTERNAL CCTV (Web-Based Monitoring Integration)
# =========================================================================

class ExternalCCTVRequest(BaseModel):
    name: str
    site_url: str
    username: Optional[str] = None
    password: Optional[str] = None
    notes: Optional[str] = None

class ExternalCCTVUpdateRequest(BaseModel):
    name: Optional[str] = None
    site_url: Optional[str] = None
    username: Optional[str] = None
    password: Optional[str] = None
    notes: Optional[str] = None
    is_active: Optional[bool] = None


@router.get("/external", summary="Daftar CCTV Eksternal (Web-based)")
def list_external_cctvs(
    db: Session = Depends(get_db),
    _: User = Depends(require_permission("cctv:view"))
):
    """Mengambil daftar semua konfigurasi CCTV eksternal."""
    dal = ExternalCCTVDAL(db)
    items = dal.get_all()
    return [
        {
            "id": item.id,
            "name": item.name,
            "site_url": item.site_url,
            "username": item.username,
            "password": item.password,
            "notes": item.notes,
            "is_active": item.is_active,
            "created_at": item.created_at.isoformat() if item.created_at else None,
            "updated_at": item.updated_at.isoformat() if item.updated_at else None,
        }
        for item in items
    ]


@router.post("/external", summary="Tambah CCTV Eksternal Baru")
def add_external_cctv(
    payload: ExternalCCTVRequest,
    db: Session = Depends(get_db),
    _: User = Depends(require_permission("cctv:manage"))
):
    """Mendaftarkan sumber CCTV eksternal baru (misal: pantau.himatech.my.id)."""
    dal = ExternalCCTVDAL(db)
    item = ExternalCCTV(
        name=payload.name,
        site_url=payload.site_url,
        username=payload.username,
        password=payload.password,
        notes=payload.notes,
        is_active=True
    )
    created = dal.create(item)
    return {"message": "CCTV Eksternal berhasil ditambahkan!", "id": created.id}


@router.put("/external/{ext_id}", summary="Update CCTV Eksternal")
def update_external_cctv(
    ext_id: int,
    payload: ExternalCCTVUpdateRequest,
    db: Session = Depends(get_db),
    _: User = Depends(require_permission("cctv:manage"))
):
    """Memperbarui konfigurasi CCTV eksternal (URL, kredensial, status)."""
    dal = ExternalCCTVDAL(db)
    item = dal.get_by_id(ext_id)
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="CCTV Eksternal tidak ditemukan!")
    if payload.name is not None:
        # pyrefly: ignore[read-only]
        item.name = payload.name
    if payload.site_url is not None:
        # pyrefly: ignore[read-only]
        item.site_url = payload.site_url
    if payload.username is not None:
        # pyrefly: ignore[read-only]
        item.username = payload.username
    if payload.password is not None:
        # pyrefly: ignore[read-only]
        item.password = payload.password
    if payload.notes is not None:
        # pyrefly: ignore[read-only]
        item.notes = payload.notes
    if payload.is_active is not None:
        # pyrefly: ignore[read-only]
        item.is_active = payload.is_active
    updated = dal.update(item)
    return {"message": "CCTV Eksternal berhasil diperbarui!", "id": updated.id}


@router.delete("/external/{ext_id}", summary="Hapus CCTV Eksternal")
def delete_external_cctv(
    ext_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_permission("cctv:manage"))
):
    """Menghapus konfigurasi CCTV eksternal."""
    dal = ExternalCCTVDAL(db)
    success = dal.delete(ext_id)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="CCTV Eksternal tidak ditemukan!")
    return {"message": "CCTV Eksternal berhasil dihapus!"}
