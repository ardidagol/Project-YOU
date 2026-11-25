"""
Video & AI Clipper Controller (VideoController)
===============================================
Mengatur endpoint API untuk Pengunggahan Video, Pemotongan Manual (Trim),
dan Pembuatan Klip Otomatis dengan Algoritma AI Clipper.
"""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, status
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.dependencies import require_permission, get_current_user
from app.services.video_service import VideoService
from app.models.entities import User

router = APIRouter(prefix="/videos", tags=["Video & AI Clipper"])

class TrimRequest(BaseModel):
    start_time: float
    end_time: float
    title: str

@router.post("/upload", summary="Unggah Berkas Video")
def upload_video(
    file: UploadFile = File(...),
    title: Optional[str] = Form(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("video:upload"))
):
    """Menerima berkas video dari form input dan menyimpannya ke sistem."""
    service = VideoService(db)
    try:
        video = service.save_uploaded_video(
            file_obj=file.file,
            original_filename=file.filename,
            user_id=current_user.id,
            title=title
        )
        return {
            "message": "Video berhasil diunggah!",
            "video": {
                "id": video.id,
                "title": video.title,
                "file_path": f"/uploads/videos/{video.stored_filename}",
                "duration_seconds": video.duration_seconds,
                "file_size_mb": video.file_size_mb,
                "created_at": video.created_at.isoformat()
            }
        }
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Gagal mengunggah video: {e}")

@router.get("", summary="Daftar Video yang Diunggah")
def list_videos(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("video:view"))
):
    """Mengambil seluruh video milik pengguna saat ini."""
    service = VideoService(db)
    videos = service.video_dal.get_by_user(current_user.id)
    return [
        {
            "id": v.id,
            "title": v.title,
            "filename": v.original_filename,
            "file_url": f"/uploads/videos/{v.stored_filename}",
            "duration_seconds": v.duration_seconds,
            "file_size_mb": v.file_size_mb,
            "status": v.status,
            "created_at": v.created_at.isoformat() if v.created_at else None,
            "clips_count": len(v.clips)
        }
        for v in videos
    ]

@router.post("/{video_id}/trim", summary="Potong Video Manual (Trim)")
def trim_video(
    video_id: int,
    payload: TrimRequest,
    db: Session = Depends(get_db),
    _: User = Depends(require_permission("video:edit"))
):
    """Memotong klip video dari start_time ke end_time."""
    service = VideoService(db)
    try:
        clip = service.trim_video(
            video_id=video_id,
            start_time=payload.start_time,
            end_time=payload.end_time,
            title=payload.title
        )
        return {
            "message": "Klip video berhasil dipotong!",
            "clip": {
                "id": clip.id,
                "title": clip.title,
                "start_time": clip.start_time,
                "end_time": clip.end_time,
                "virality_score": clip.virality_score,
                "summary": clip.ai_summary
            }
        }
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

@router.post("/{video_id}/ai-clip", summary="Jalankan AI Auto Clipper")
def ai_auto_clip(
    video_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_permission("video:edit"))
):
    """
    Fitur AI Clipper:
    Secara cerdas membedah video panjang menjadi klip-klip viral otomatis
    lengkap dengan hook, ringkasan, dan estimasi virality score!
    """
    service = VideoService(db)
    try:
        clips = service.ai_auto_clipper(video_id)
        return {
            "message": f"Berhasil memproduksi {len(clips)} Klip AI Viral!",
            "clips": [
                {
                    "id": c.id,
                    "title": c.title,
                    "start_time": c.start_time,
                    "end_time": c.end_time,
                    "virality_score": c.virality_score,
                    "summary": c.ai_summary
                }
                for c in clips
            ]
        }
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

@router.get("/{video_id}/clips", summary="Ambil Daftar Klip Suatu Video")
def get_video_clips(
    video_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_permission("video:view"))
):
    """Daftar seluruh potongan klip dari suatu video."""
    service = VideoService(db)
    clips = service.video_dal.get_clips_by_video(video_id)
    return [
        {
            "id": c.id,
            "title": c.title,
            "start_time": c.start_time,
            "end_time": c.end_time,
            "duration": round(c.end_time - c.start_time, 1),
            "virality_score": c.virality_score,
            "summary": c.ai_summary,
            "created_at": c.created_at.isoformat() if c.created_at else None
        }
        for c in clips
    ]
