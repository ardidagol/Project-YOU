"""
Clip Jobs & Opus-style AI Clipper Controller
============================================
Endpoint untuk:
- Mengunggah video untuk dipotong secara otomatis oleh AI
- Monitoring progress pemotongan (0 - 100%)
- Mengunduh hasil klip (file serving)
- Menerbitkan klip langsung ke YouTube
"""

import os
import shutil
from pathlib import Path
from typing import Optional, Dict, Any, List
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form, Query
from fastapi.responses import FileResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.config import settings
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.dal.clip_dal import ClipDAL
from app.services.clip_processor_service import ClipProcessorService
from app.services.youtube_service import YouTubeService

_download_bearer = HTTPBearer(auto_error=False)

router = APIRouter(
    prefix="/clips",
    tags=["Auto Clip & Opus-style AI Video Cutter"]
)

class CreateClipJobJson(BaseModel):
    file_path: str
    min_duration: Optional[float] = 15.0
    max_duration: Optional[float] = 60.0
    target_count: Optional[int] = 5
    mode: Optional[str] = "auto"

class UploadClipYouTubeRequest(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    tags: Optional[str] = None
    privacy: Optional[str] = "unlisted"
    category: Optional[str] = "22"

@router.get("/jobs", summary="Daftar Pekerjaan Potong Video", dependencies=[Depends(get_current_user)])
def list_clip_jobs(db: Session = Depends(get_db)):
    dal = ClipDAL(db)
    jobs = dal.get_all_jobs()
    return [
        {
            "id": j.id,
            "original_filename": j.original_filename,
            "file_size": j.file_size,
            "status": j.status,
            "mode": j.mode,
            "min_duration": j.min_duration,
            "max_duration": j.max_duration,
            "target_count": j.target_count,
            "progress": j.progress,
            "clips": j.clips or [],
            "error_message": j.error_message,
            "created_at": j.created_at.isoformat() if j.created_at else None,
            "completed_at": j.completed_at.isoformat() if j.completed_at else None
        }
        for j in jobs
    ]

@router.get("/jobs/{job_id}", summary="Detail Pekerjaan & Klip Terpotong", dependencies=[Depends(get_current_user)])
def get_clip_job(job_id: int, db: Session = Depends(get_db)):
    dal = ClipDAL(db)
    job = dal.get_job_by_id(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job tidak ditemukan")
    clips = dal.get_clips_by_job(job_id)
    return {
        "id": job.id,
        "original_filename": job.original_filename,
        "file_size": job.file_size,
        "status": job.status,
        "mode": job.mode,
        "min_duration": job.min_duration,
        "max_duration": job.max_duration,
        "target_count": job.target_count,
        "progress": job.progress,
        "error_message": job.error_message,
        "created_at": job.created_at.isoformat() if job.created_at else None,
        "completed_at": job.completed_at.isoformat() if job.completed_at else None,
        "clips": [
            {
                "id": c.id,
                "clip_index": c.clip_index,
                "start_time": c.start_time,
                "end_time": c.end_time,
                "duration": c.duration,
                "score": c.score,
                "label": c.label,
                "file_name": c.file_name,
                "file_size": c.file_size,
                "youtube_ready": bool(c.youtube_ready),
                "uploaded_to_youtube": bool(c.uploaded_to_youtube),
                "youtube_id": c.youtube_id
            }
            for c in clips
        ]
    }

@router.post("/jobs", summary="Mulai Pemotongan Video Otomatis", dependencies=[Depends(get_current_user)])
async def create_clip_job(
    file: Optional[UploadFile] = File(None),
    file_path: Optional[str] = Form(None),
    min_duration: Optional[float] = Form(15.0),
    max_duration: Optional[float] = Form(60.0),
    target_count: Optional[int] = Form(5),
    mode: Optional[str] = Form("auto"),
    db: Session = Depends(get_db)
):
    dal = ClipDAL(db)
    processor = ClipProcessorService(db)

    if file:
        # Simpan file upload ke folder
        ext = Path(file.filename or "video.mp4").suffix
        save_path = settings.VIDEO_DIR / f"clipjob_{file.filename}"
        with open(save_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        input_file = str(save_path)
        original_filename = file.filename or "video.mp4"
        file_size = save_path.stat().st_size
    elif file_path:
        if not os.path.exists(file_path):
            raise HTTPException(status_code=400, detail=f"File tidak ditemukan di server: {file_path}")
        input_file = file_path
        original_filename = os.path.basename(file_path)
        file_size = os.path.getsize(file_path)
    else:
        raise HTTPException(status_code=400, detail="Unggah berkas video (multipart) atau masukkan file_path")

    job_data = {
        "original_file": input_file,
        "original_filename": original_filename,
        "file_size": file_size,
        "status": "queued",
        "mode": mode or "auto",
        "min_duration": min_duration,
        "max_duration": max_duration,
        "target_count": target_count
    }
    job = dal.create_job(job_data)

    # Jalankan background processing
    processor.start_clip_job_async(job.id)

    return {
        "id": job.id,
        "status": "queued",
        "message": "Job pemotongan video cerdas berhasil dimulai di latar belakang",
        "original_filename": original_filename,
        "mode": mode,
        "min_duration": min_duration,
        "max_duration": max_duration,
        "target_count": target_count
    }

@router.delete("/jobs/{job_id}", summary="Hapus Job & Berkas Klip", dependencies=[Depends(get_current_user)])
def delete_clip_job(job_id: int, db: Session = Depends(get_db)):
    dal = ClipDAL(db)
    job = dal.get_job_by_id(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job tidak ditemukan")

    # Bersihkan folder hasil potongan jika ada
    job_dir = settings.CLIP_DIR / f"job_{job_id}"
    if job_dir.exists():
        shutil.rmtree(job_dir, ignore_errors=True)

    dal.delete_job(job_id)
    return {"success": True}

@router.get("", summary="Daftar Semua Klip", dependencies=[Depends(get_current_user)])
def list_clips(job_id: Optional[int] = Query(None), db: Session = Depends(get_db)):
    dal = ClipDAL(db)
    clips = dal.get_all_clips(job_id=job_id)
    return [
        {
            "id": c.id,
            "job_id": c.job_id,
            "clip_index": c.clip_index,
            "start_time": c.start_time,
            "end_time": c.end_time,
            "duration": c.duration,
            "score": c.score,
            "label": c.label,
            "file_name": c.file_name,
            "file_size": c.file_size,
            "youtube_ready": bool(c.youtube_ready),
            "uploaded_to_youtube": bool(c.uploaded_to_youtube),
            "youtube_id": c.youtube_id,
            "created_at": c.created_at.isoformat() if c.created_at else None
        }
        for c in clips
    ]

@router.get("/{clip_id}/download", summary="Download File Klip Video")
def download_clip(
    clip_id: int,
    token: Optional[str] = Query(None, description="Opsional Bearer token untuk tautan unduh langsung"),
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(_download_bearer),
    db: Session = Depends(get_db)
):
    resolved_creds = credentials or (
        HTTPAuthorizationCredentials(scheme="Bearer", credentials=token) if token else None
    )
    get_current_user(credentials=resolved_creds, db=db)

    dal = ClipDAL(db)
    clip = dal.get_clip_by_id(clip_id)
    if not clip or not clip.file_path or not os.path.exists(clip.file_path):
        raise HTTPException(status_code=404, detail="File klip video tidak ditemukan di server")
    return FileResponse(
        path=clip.file_path,
        media_type="video/mp4",
        filename=clip.file_name or f"clip_{clip_id}.mp4"
    )

@router.post("/{clip_id}/upload-youtube", summary="Publikasikan Klip ke YouTube", dependencies=[Depends(get_current_user)])
def upload_clip_to_youtube(
    clip_id: int,
    payload: UploadClipYouTubeRequest,
    db: Session = Depends(get_db)
):
    dal = ClipDAL(db)
    clip = dal.get_clip_by_id(clip_id)
    if not clip or not clip.file_path or not os.path.exists(clip.file_path):
        raise HTTPException(status_code=404, detail="Klip tidak ditemukan")

    yt_service = YouTubeService(db)
    try:
        title = payload.title or clip.label or clip.file_name or f"Klip Studio #{clip.id}"
        result = yt_service.upload_local_file(
            file_path=clip.file_path,
            title=title,
            description=payload.description or f"Cuplikan menarik dipotong dengan AI Clipper.",
            tags=payload.tags or "shorts, viral, klip, studio",
            privacy=payload.privacy or "unlisted",
            category=payload.category or "22"
        )
        dal.mark_clip_uploaded(clip_id, result.get("youtube_id", ""))
        return {"success": True, **result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Gagal upload ke YouTube: {str(e)}")
