"""
CCTV Monitor Service (CCTVService)
==================================
Lapisan Logika Bisnis untuk Pemantauan CCTV Rumah.
- Mengelola kamera pengawas (Pintu Depan, Garasi, Ruang Tamu, Halaman)
- Live MJPEG Stream Generator (Mengalirkan video real-time dinamis ke browser)
- Pengambilan Snapshot dan Log Deteksi Gerakan (Motion Alarm)
"""

import io
import time
from datetime import datetime
from typing import List, Optional
from PIL import Image, ImageDraw, ImageFont
from sqlalchemy.orm import Session
from app.config import settings
from app.dal.cctv_dal import CCTVDAL
from app.models.entities import CCTVCamera, CCTVEvent

class CCTVService:
    def __init__(self, db: Session):
        self.db = db
        self.cctv_dal = CCTVDAL(db)

    def list_cameras(self) -> List[CCTVCamera]:
        """Mengambil seluruh daftar kamera terpasang."""
        return self.cctv_dal.get_all()

    def get_camera(self, camera_id: int) -> Optional[CCTVCamera]:
        """Detail kamera berdasarkan ID."""
        return self.cctv_dal.get_by_id(camera_id)

    def add_camera(self, name: str, location: str, stream_url: Optional[str] = None) -> CCTVCamera:
        """Menambahkan kamera baru."""
        cam = CCTVCamera(
            name=name,
            location=location,
            stream_url=stream_url or f"rtsp://192.168.1.{len(self.list_cameras()) + 20}:554/live",
            status="online",
            is_recording=True,
            motion_detection=True
        )
        return self.cctv_dal.create(cam)

    def toggle_recording(self, camera_id: int) -> CCTVCamera:
        """Mengaktifkan / Menonaktifkan status perekaman video kamera."""
        cam = self.cctv_dal.get_by_id(camera_id)
        if not cam:
            raise ValueError("Kamera tidak ditemukan!")
        cam.is_recording = not bool(cam.is_recording)
        return self.cctv_dal.update(cam)

    def trigger_motion_alert(self, camera_id: int, note: str = "Sensor PIR Mendeteksi Gerakan") -> CCTVEvent:
        """Memicu alarm deteksi gerakan dan otomatis mengambil snapshot."""
        cam = self.cctv_dal.get_by_id(camera_id)
        if not cam:
            raise ValueError("Kamera tidak ditemukan!")

        snapshot_filename = f"cctv_{camera_id}_{int(time.time())}.jpg"
        snapshot_path = settings.SNAPSHOT_DIR / snapshot_filename

        # Buat gambar snapshot
        frame_bytes = self.generate_frame_bytes(cam.name, cam.location, is_alert=True)
        with open(snapshot_path, "wb") as f:
            f.write(frame_bytes)

        event = self.cctv_dal.log_event(
            camera_id=camera_id,
            event_type="motion_detected",
            description=f"{cam.name} ({cam.location}): {note}",
            snapshot_path=f"/uploads/snapshots/{snapshot_filename}"
        )
        return event

    def list_recent_events(self, limit: int = 20) -> List[CCTVEvent]:
        """Daftar riwayat alarm deteksi gerak terbaru."""
        return self.cctv_dal.get_recent_events(limit)

    def generate_frame_bytes(self, cam_name: str, location: str, is_alert: bool = False) -> bytes:
        """
        Menghasilkan frame video / snapshot secara dinamis.
        Menampilkan jam realtime, nama kamera, radar sweep, dan indikator REC.
        """
        width, height = 640, 360
        # Background warna studio gelap
        img = Image.new("RGB", (width, height), color=(15, 23, 20))
        draw = ImageDraw.Draw(img)

        # Garis grid radar pemantau
        for x in range(0, width, 40):
            draw.line([(x, 0), (x, height)], fill=(25, 45, 40), width=1)
        for y in range(0, height, 40):
            draw.line([(0, y), (width, y)], fill=(25, 45, 40), width=1)

        # Crosshair tengah
        cx, cy = width // 2, height // 2
        draw.line([(cx - 20, cy), (cx + 20, cy)], fill=(59, 157, 130), width=1)
        draw.line([(cx, cy - 20), (cx, cy + 20)], fill=(59, 157, 130), width=1)
        draw.ellipse([(cx - 30, cy - 30), (cx + 30, cy + 30)], outline=(59, 157, 130), width=1)

        # Jam Realtime
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # Overlay Teks
        draw.text((15, 15), f"CAM: {cam_name.upper()} | {location.upper()}", fill=(255, 255, 255))
        draw.text((15, 35), f"LIVE | 30 FPS | FHD 1080p", fill=(142, 182, 155))
        draw.text((width - 190, 15), current_time, fill=(255, 255, 255))

        # Indikator REC (Merah berkedip)
        if int(time.time()) % 2 == 0:
            draw.ellipse([(width - 30, 35), (width - 15, 50)], fill=(220, 53, 69))
            draw.text((width - 65, 36), "REC", fill=(220, 53, 69))

        # Alert Box jika ada gerakan
        if is_alert:
            draw.rectangle([(width // 2 - 140, height - 50), (width // 2 + 140, height - 15)], fill=(220, 53, 69))
            draw.text((width // 2 - 120, height - 42), "⚠️ GERAKAN TERDETEKSI!", fill=(255, 255, 255))

        # Render ke format JPEG
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=75)
        return buf.getvalue()

    def generate_mjpeg_stream(self, camera_id: int):
        """
        Generator Stream MJPEG real-time untuk ditonton langsung di browser
        melalui elemen `<img src="/api/cctv/{id}/stream" />`.
        """
        cam = self.cctv_dal.get_by_id(camera_id)
        cam_name = cam.name if cam else f"Camera #{camera_id}"
        loc = cam.location if cam else "Home"

        while True:
            frame_bytes = self.generate_frame_bytes(cam_name, loc)
            yield (b"--frame\r\n"
                   b"Content-Type: image/jpeg\r\n\r\n" + frame_bytes + b"\r\n")
            time.sleep(0.1) # ~10 FPS update
