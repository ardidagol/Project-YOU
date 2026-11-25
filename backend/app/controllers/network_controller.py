"""
Network Monitor Controller (NetworkController)
==============================================
Mengatur endpoint API untuk Pemantauan Jaringan Rumah, Ping Test Riil,
Pemindaian Subnet (Scan), dan Pengelolaan CRUD Perangkat Terhubung.
"""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.dependencies import require_permission
from app.services.network_service import NetworkService
from app.models.entities import User

router = APIRouter(prefix="/network", tags=["Network Monitor"])

class PingRequest(BaseModel):
    host: str

class DeviceCreateRequest(BaseModel):
    ip_address: str
    hostname: str
    mac_address: Optional[str] = "-"
    vendor: Optional[str] = "Generic"
    device_type: Optional[str] = "other"

class DeviceUpdateRequest(BaseModel):
    ip_address: Optional[str] = None
    hostname: Optional[str] = None
    mac_address: Optional[str] = None
    vendor: Optional[str] = None
    device_type: Optional[str] = None

class ScanRequest(BaseModel):
    sweep_subnet: Optional[bool] = False

@router.get("/stats", summary="Statistik & Status Jaringan Rumah Akurat")
def get_network_stats(
    db: Session = Depends(get_db),
    _: User = Depends(require_permission("network:view"))
):
    """Mengambil ringkasan performa bandwidth, latency riil, dan status perangkat."""
    service = NetworkService(db)
    stats = service.get_network_dashboard_stats()
    return {
        "total_devices": stats["total_devices"],
        "online_devices": stats["online_devices"],
        "offline_devices": stats["offline_devices"],
        "avg_latency_ms": stats["avg_latency_ms"],
        "wan_online": stats["wan_online"],
        "wan_latency_ms": stats["wan_latency_ms"],
        "gateway_online": stats["gateway_online"],
        "gateway_latency_ms": stats["gateway_latency_ms"],
        "download_speed_mbps": stats["download_speed_mbps"],
        "upload_speed_mbps": stats["upload_speed_mbps"],
        "devices": [
            {
                "id": d.id,
                "ip_address": d.ip_address,
                "mac_address": d.mac_address,
                "hostname": d.hostname,
                "vendor": d.vendor,
                "device_type": d.device_type,
                "is_online": d.is_online,
                "latency_ms": d.latency_ms,
                "last_seen": d.last_seen.strftime("%Y-%m-%d %H:%M:%S") if d.last_seen else None
            }
            for d in stats["devices"]
        ]
    }

@router.post("/scan", summary="Pindai Ulang Seluruh Perangkat di Jaringan")
def trigger_network_scan(
    payload: Optional[ScanRequest] = None,
    db: Session = Depends(get_db),
    _: User = Depends(require_permission("network:scan"))
):
    """Menjalankan pemindaian ping paralel ke seluruh perangkat dan opsional sweep subnet."""
    service = NetworkService(db)
    sweep = payload.sweep_subnet if payload else False
    assert sweep is not None
    devices = service.scan_network_devices(sweep_subnet=sweep)
    online_count = sum(1 for d in devices if d.is_online)
    return {
        "message": f"Pemindaian selesai! {online_count} dari {len(devices)} perangkat aktif terdeteksi.",
        "devices_count": len(devices),
        "online_count": online_count
    }

@router.post("/ping", summary="Uji Ping ke Host Tertentu")
def ping_single_host(
    payload: PingRequest,
    db: Session = Depends(get_db),
    _: User = Depends(require_permission("network:scan"))
):
    """Menguji ping riil ke IP / Domain tertentu."""
    service = NetworkService(db)
    res = service.ping_host(payload.host)
    return res

@router.post("/devices/{device_id}/ping", summary="Uji Ping ke Perangkat Tertentu")
def ping_single_device(
    device_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_permission("network:scan"))
):
    """Menguji ping ke perangkat yang tersimpan di database dan memperbarui statusnya."""
    service = NetworkService(db)
    device = service.ping_device(device_id)
    if not device:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Perangkat tidak ditemukan")
    return {
        "id": device.id,
        "hostname": device.hostname,
        "ip_address": device.ip_address,
        "is_online": device.is_online,
        "latency_ms": device.latency_ms,
        "last_seen": device.last_seen.strftime("%Y-%m-%d %H:%M:%S") if device.last_seen else None
    }

@router.post("/devices", summary="Tambah Perangkat Baru untuk Dimonitor")
def add_new_device(
    payload: DeviceCreateRequest,
    db: Session = Depends(get_db),
    _: User = Depends(require_permission("network:scan"))
):
    """Menambahkan perangkat baru secara manual ke monitoring jaringan."""
    service = NetworkService(db)
    try:
        new_dev = service.add_device(payload.dict())
        return {
            "message": f"Perangkat '{new_dev.hostname}' ({new_dev.ip_address}) berhasil didaftarkan.",
            "device": {
                "id": new_dev.id,
                "ip_address": new_dev.ip_address,
                "hostname": new_dev.hostname,
                "is_online": new_dev.is_online,
                "latency_ms": new_dev.latency_ms
            }
        }
    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(ve))

@router.put("/devices/{device_id}", summary="Perbarui Data Perangkat")
def update_existing_device(
    device_id: int,
    payload: DeviceUpdateRequest,
    db: Session = Depends(get_db),
    _: User = Depends(require_permission("network:scan"))
):
    """Memperbarui nama, tipe, vendor, atau IP perangkat."""
    service = NetworkService(db)
    try:
        dev = service.update_device(device_id, payload.dict(exclude_unset=True))
        if not dev:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Perangkat tidak ditemukan")
        return {"message": "Data perangkat berhasil diperbarui.", "id": dev.id}
    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(ve))

@router.delete("/devices/{device_id}", summary="Hapus Perangkat dari Monitor")
def remove_device(
    device_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_permission("network:scan"))
):
    """Menghapus perangkat dari database monitoring jaringan."""
    service = NetworkService(db)
    success = service.delete_device(device_id)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Perangkat tidak ditemukan")
    return {"message": "Perangkat berhasil dihapus dari pemantauan."}
