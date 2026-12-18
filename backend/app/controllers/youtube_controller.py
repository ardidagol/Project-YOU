"""
YouTube Publisher Controller (YouTubeController)
=================================================
Mengatur endpoint API untuk Penjadwalan, Pengaturan OAuth, dan
Pengunggahan Video ke YouTube.
"""

import os
import shutil
from typing import Optional, Dict, Any, List
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form, Query
from fastapi.responses import FileResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.dependencies import require_permission, get_current_user
from app.services.youtube_service import (
    YouTubeService,
    resolve_scheduler_path,
    VIDEO_EXTENSIONS,
    YOUTUBE_CATEGORIES,
    CATEGORY_DEFAULT_TAGS,
)
from app.models.entities import User
from app.config import settings

router = APIRouter(prefix="/youtube", tags=["YouTube Publisher"])

class SaveSettingsRequest(BaseModel):
    settings: Dict[str, Any]

class ExchangeCodeRequest(BaseModel):
    code: str
    redirect_uri: Optional[str] = "urn:ietf:wg:oauth:2.0:oob"

class RecordVideoRequest(BaseModel):
    youtube_id: str
    title: str
    description: Optional[str] = None
    privacy: Optional[str] = "unlisted"
    tags: Optional[str] = None
    category: Optional[str] = "28"
    video_url: Optional[str] = None
    file_name: Optional[str] = None
    file_size: Optional[int] = 0

class UploadLocalRequest(BaseModel):
    file_path: str
    title: Optional[str] = None
    description: Optional[str] = None
    tags: Optional[str] = None
    privacy: Optional[str] = "unlisted"
    category: Optional[str] = "28"
    thumbnail_mode: Optional[str] = None
    thumbnail_path: Optional[str] = None

class QueueUploadRequest(BaseModel):
    video_id: Optional[int] = None
    title: str
    description: str
    tags: str
    privacy_status: str = "unlisted"
    category_id: str = "28"

class YouTubeScheduleProfileRequest(BaseModel):
    title: str
    description_note: Optional[str] = None
    folder: Optional[str] = ""
    enabled: Optional[bool] = True
    mode: Optional[str] = "specific_days"
    active_days: Optional[List[str]] = ["Mon", "Tue", "Wed", "Thu", "Fri"]
    upload_times: Optional[List[str]] = ["09:00", "17:00"]
    interval_minutes: Optional[int] = 30
    daily_limit: Optional[str] = "2"
    timezone_offset: Optional[str] = "7"
    auto_delete_days: Optional[int] = 7
    title_format: Optional[str] = "{filename}"
    description: Optional[str] = ""
    tags: Optional[str] = ""
    privacy: Optional[str] = "unlisted"
    category: Optional[str] = "28"
    niche: Optional[str] = None
    ai_title_mode: Optional[str] = "hybrid"
    thumbnail_mode: Optional[str] = "auto_frame"
    refresh_token: Optional[str] = "__KEEP__"


class CustomNicheRequest(BaseModel):
    key: Optional[str] = None
    label: str
    youtube_category_id: str = "24"
    tone: Optional[str] = "diskusi"
    auto_shorts: Optional[bool] = False
    sample_channels: Optional[str] = "Custom Channel"
    tags: Optional[str] = ""


class GenerateTitleRequest(BaseModel):
    filename: str
    category_id: Optional[str] = None
    niche: Optional[str] = None
    ai_mode: Optional[str] = None

# =========================================================================
# 1. PENGATURAN (SETTINGS) & OAUTH GOOGLE
# =========================================================================

@router.get("/settings", summary="Ambil Seluruh Pengaturan YouTube")
def get_settings(
    db: Session = Depends(get_db),
    _: User = Depends(require_permission("youtube:view"))
):
    """Mendapatkan seluruh pengaturan format, scheduler, dan kredensial YouTube."""
    service = YouTubeService(db)
    return service.get_settings(mask_secret=True)

@router.post("/settings", summary="Simpan Pengaturan YouTube")
def save_settings(
    payload: Dict[str, Any],
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("youtube:upload"))
):
    """Menyimpan key-value pengaturan format, scheduler, dan Google OAuth."""
    service = YouTubeService(db)
    data = dict(payload)
    if any(k.startswith("scheduler_") for k in data.keys()):
        data["scheduler_owner_id"] = str(current_user.id)
    return service.save_settings(data)


@router.get("/categories", summary="Daftar Kategori YouTube, Niche Konten & Tag Bawaan Lengkap")
def get_youtube_categories(
    db: Session = Depends(get_db),
    _: User = Depends(require_permission("youtube:view"))
):
    """Mengembalikan daftar kategori YouTube resmi, tema/niche konten (termasuk custom), & tag bawaan."""
    service = YouTubeService(db)
    return {
        "categories": YOUTUBE_CATEGORIES,
        "default_tags_by_category": CATEGORY_DEFAULT_TAGS,
        "niches": service.list_all_niches(),
    }


@router.post("/niches", summary="Tambah atau Update Kategori/Tema Konten Custom")
def save_custom_niche(
    payload: CustomNicheRequest,
    db: Session = Depends(get_db),
    _: User = Depends(require_permission("youtube:upload"))
):
    try:
        return YouTubeService(db).save_custom_niche(payload.model_dump())
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))


@router.delete("/niches/{niche_key}", summary="Hapus Tema/Kategori Custom")
def delete_custom_niche(
    niche_key: str,
    db: Session = Depends(get_db),
    _: User = Depends(require_permission("youtube:upload"))
):
    try:
        return YouTubeService(db).delete_custom_niche(niche_key)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc))


@router.post("/generate-title", summary="Racik Judul Menarik, Deskripsi & Tags (Gemini + Smart Lokal)")
def generate_smart_title(
    payload: GenerateTitleRequest,
    db: Session = Depends(get_db),
    _: User = Depends(require_permission("youtube:upload"))
):
    return YouTubeService(db).generate_smart_metadata(
        raw_filename=payload.filename,
        category_id=payload.category_id,
        niche_key=payload.niche,
        ai_mode=payload.ai_mode,
    )


@router.post("/settings/reset-template", summary="Reset Template Judul, Deskripsi & Tag ke Default")
def reset_template_defaults(
    category: Optional[str] = Query(None, description="ID Kategori YouTube target"),
    db: Session = Depends(get_db),
    _: User = Depends(require_permission("youtube:upload"))
):
    """Mengembalikan template judul, deskripsi (bersih), dan tags ke default kategori."""
    return YouTubeService(db).reset_template_defaults(category_id=category)


@router.post("/settings/default-thumbnail", summary="Upload Gambar Thumbnail Default YouTube")
async def upload_default_thumbnail(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    _: User = Depends(require_permission("youtube:upload"))
):
    """Menyimpan gambar default thumbnail (dipakai saat mode custom_default atau fallback scheduler)."""
    upload_dir = Path("uploads/temp")
    upload_dir.mkdir(parents=True, exist_ok=True)
    tmp_img = upload_dir / f"def_thumb_{file.filename}"
    try:
        with open(tmp_img, "wb") as buf:
            shutil.copyfileobj(file.file, buf)
        return YouTubeService(db).save_default_thumbnail(str(tmp_img))
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Gagal memproses gambar thumbnail: {exc}")
    finally:
        if tmp_img.exists():
            try:
                os.remove(tmp_img)
            except Exception:
                pass


@router.get("/settings/default-thumbnail/preview", summary="Preview Gambar Thumbnail Default")
def preview_default_thumbnail(db: Session = Depends(get_db)):
    service = YouTubeService(db)
    thumb_path = service.get_settings(mask_secret=True).get("default_thumbnail_path", "").strip()
    if not thumb_path or not os.path.exists(thumb_path):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Thumbnail default belum diatur.")
    return FileResponse(thumb_path, media_type="image/jpeg")

@router.get("/auth/url", summary="Generate Google OAuth Login URL")
def get_auth_url(
    redirect_uri: Optional[str] = "urn:ietf:wg:oauth:2.0:oob",
    db: Session = Depends(get_db),
    _: User = Depends(require_permission("youtube:upload"))
):
    """Menghasilkan URL persetujuan OAuth2 Google."""
    service = YouTubeService(db)
    try:
        assert redirect_uri is not None
        return service.get_auth_url(redirect_uri=redirect_uri)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

@router.post("/auth/exchange", summary="Tukar Auth Code Google")
def exchange_code(
    payload: ExchangeCodeRequest,
    db: Session = Depends(get_db),
    _: User = Depends(require_permission("youtube:upload"))
):
    """Menukar authorization code menjadi refresh token & access token."""
    service = YouTubeService(db)
    try:
        return service.exchange_code(payload.code, payload.redirect_uri or "urn:ietf:wg:oauth:2.0:oob")
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

@router.post("/refresh-token", summary="Refresh Google Access Token")
def refresh_token(
    db: Session = Depends(get_db),
    _: User = Depends(require_permission("youtube:upload"))
):
    """Memperbarui access token YouTube secara manual atau otomatis."""
    service = YouTubeService(db)
    try:
        result = service.refresh_access_token(force=True)
        if result.get("warning") and not result.get("refreshed"):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=result["warning"])
        return {
            "success": True,
            "refreshed": result.get("refreshed", False),
            "token_expiry": result.get("token_expiry"),
            "last_refresh_at": result.get("last_refresh_at")
        }
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

# =========================================================================
# 2. RIWAYAT & MANAJEMEN VIDEO YOUTUBE
# =========================================================================

@router.get("/videos", summary="Daftar Riwayat Video YouTube")
@router.get("/uploads", summary="Daftar Antrean & Riwayat YouTube")
def list_videos(
    db: Session = Depends(get_db),
    _: User = Depends(require_permission("youtube:view"))
):
    """Mengambil riwayat seluruh video yang pernah diunggah ke YouTube."""
    service = YouTubeService(db)
    records = service.list_all_uploads()
    return [
        {
            "id": r.id,
            "youtube_id": r.youtube_id,
            "title": r.title,
            "description": r.description,
            "tags": r.tags,
            "privacy": r.privacy_status,
            "privacy_status": r.privacy_status,
            "category": r.category_id,
            "category_id": r.category_id,
            "status": r.status,
            "progress": r.progress_percentage,
            "video_url": r.youtube_url or (f"https://youtu.be/{r.youtube_id}" if r.youtube_id else None),
            "thumbnail_url": f"https://i.ytimg.com/vi/{r.youtube_id}/mqdefault.jpg" if r.youtube_id else None,
            "file_name": r.file_name,
            "file_size": r.file_size,
            "created_at": r.created_at.isoformat() if r.created_at else None
        }
        for r in records
    ]

@router.post("/videos", summary="Catat Video yang Baru Diupload")
def record_video(
    payload: RecordVideoRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("youtube:upload"))
):
    """Menyimpan entri video baru ke riwayat database (dipanggil setelah upload client berhasil)."""
    service = YouTubeService(db)
    record = service.record_uploaded_video(payload.dict(), user_id=current_user.id)
    return {
        "success": True,
        "id": record.id,
        "youtube_id": record.youtube_id,
        "title": record.title,
        "video_url": record.youtube_url
    }

@router.delete("/videos/{video_id}", summary="Hapus Video dari Riwayat")
def delete_video(
    video_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_permission("youtube:upload"))
):
    """Menghapus entri video dari database."""
    service = YouTubeService(db)
    success = service.delete_video(video_id)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Video tidak ditemukan!")
    return {"success": True, "message": "Video berhasil dihapus dari riwayat."}

@router.post("/videos/{video_key}/thumbnail", summary="Upload / Ganti Thumbnail Video YouTube")
async def set_existing_video_thumbnail(
    video_key: str,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    _: User = Depends(require_permission("youtube:upload"))
):
    """Mengunggah/mengubah thumbnail untuk video YouTube yang sudah ada di riwayat."""
    from app.models.entities import YouTubeUpload
    service = YouTubeService(db)
    yt_id = video_key.strip()
    if video_key.isdigit():
        row = db.query(YouTubeUpload).filter(YouTubeUpload.id == int(video_key)).first()
        if row and row.youtube_id:
            yt_id = row.youtube_id

    upload_dir = Path("uploads/temp")
    upload_dir.mkdir(parents=True, exist_ok=True)
    tmp_thumb = upload_dir / f"thumb_{file.filename}"
    try:
        with open(tmp_thumb, "wb") as buf:
            shutil.copyfileobj(file.file, buf)
        res = service.upload_thumbnail_from_file(yt_id, str(tmp_thumb))
        return {"success": True, "youtube_id": yt_id, **res}
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))
    finally:
        if tmp_thumb.exists():
            try:
                os.remove(tmp_thumb)
            except Exception:
                pass


# =========================================================================
# 3. PROSES PENGUNGGAHAN (UPLOAD)
# =========================================================================

@router.post("/upload-file", summary="Upload File Video Langsung (Multipart)")
async def upload_video_file(
    file: UploadFile = File(...),
    title: Optional[str] = Form(None),
    description: Optional[str] = Form(None),
    tags: Optional[str] = Form(None),
    privacy: Optional[str] = Form("unlisted"),
    category: Optional[str] = Form("28"),
    thumbnail_mode: Optional[str] = Form(None),
    thumbnail: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("youtube:upload"))
):
    """Mengunggah file video + opsional thumbnail dari klien ke YouTube via Google API."""
    upload_dir = Path("uploads/temp")
    upload_dir.mkdir(parents=True, exist_ok=True)
    tmp_path = upload_dir / f"yt_{file.filename}"
    tmp_thumb = (upload_dir / f"yt_thumb_{thumbnail.filename}") if thumbnail and thumbnail.filename else None

    try:
        with open(tmp_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        if tmp_thumb is not None and thumbnail is not None:
            with open(tmp_thumb, "wb") as tbuf:
                shutil.copyfileobj(thumbnail.file, tbuf)

        service = YouTubeService(db)
        meta = {
            "title": title,
            "description": description,
            "tags": tags,
            "privacy": privacy,
            "category": category,
            "thumbnail_mode": thumbnail_mode,
        }
        result = service.upload_to_youtube(
            str(tmp_path),
            override_meta=meta,
            user_id=current_user.id,
            thumbnail_path=str(tmp_thumb) if tmp_thumb else None
        )
        return {"success": True, **result}
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    finally:
        for p in (tmp_path, tmp_thumb):
            if p and p.exists():
                try:
                    os.remove(p)
                except Exception:
                    pass

def _resolve_scheduler_path(raw_path: str, expect_dir: bool = True) -> Path:
    """Wrapper HTTPException untuk resolve_scheduler_path dari YouTubeService."""
    try:
        return resolve_scheduler_path(raw_path, expect_dir=expect_dir)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))
    except FileNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc))


@router.post("/upload-local", summary="Upload Video dari Path Server Lokal")
def upload_local_file(
    payload: UploadLocalRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("youtube:upload"))
):
    """Mengunggah video yang sudah ada di penyimpanan server lokal."""
    service = YouTubeService(db)
    try:
        resolved_file = _resolve_scheduler_path(payload.file_path, expect_dir=False)
        result = service.upload_to_youtube(
            file_path=str(resolved_file),
            override_meta=payload.dict(),
            user_id=current_user.id
        )
        return {"success": True, **result}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

@router.get("/scan", summary="Pindai Berkas Video di Direktori Folder")
def scan_video_folder(
    folder: str = Query(..., description="Path folder yang akan dipindai"),
    db: Session = Depends(get_db),
    _: User = Depends(require_permission("youtube:view"))
):
    """Memindai file video dalam direktori yang ditentukan (mendukung path Linux, Windows, dan mount Docker)."""
    target_dir = _resolve_scheduler_path(folder, expect_dir=True)
    yt_service = YouTubeService(db)
    uploaded_map = yt_service.get_uploaded_records_map()
    found_files = []

    for entry in sorted(target_dir.iterdir(), key=lambda p: p.name.lower()):
        if entry.is_file() and entry.suffix.lower() in VIDEO_EXTENSIONS:
            try:
                size = entry.stat().st_size
            except Exception:
                size = 0
            uploaded_at = uploaded_map.get(entry.name)
            found_files.append({
                "fileName": entry.name,
                "filePath": str(entry.resolve()),
                "size": size,
                "isUploaded": uploaded_at is not None,
                "uploadedAt": uploaded_at.isoformat() + "Z" if uploaded_at else None
            })

    return {
        "success": True,
        "folder": folder,
        "resolved_path": str(target_dir.resolve()),
        "count": len(found_files),
        "files": found_files
    }


@router.get("/scheduler/status", summary="Status Live Auto-Upload Scheduler")
def get_scheduler_status(
    db: Session = Depends(get_db),
    _: User = Depends(require_permission("youtube:view"))
):
    """Melihat apakah scheduler aktif, kuota hari ini, jadwal berikutnya, dan log eksekusi terakhir."""
    return YouTubeService(db).get_scheduler_status()


@router.post("/scheduler/run-now", summary="Jalankan Scheduler Upload Sekarang")
def run_scheduler_now(
    db: Session = Depends(get_db),
    _: User = Depends(require_permission("youtube:upload"))
):
    """Memicu eksekusi 1 siklus upload scheduler global secara manual saat ini juga."""
    result = YouTubeService(db).run_scheduler_cycle(force=True)
    if result.get("error"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=result["error"])
    if result.get("skipped") and result.get("reason") in ("no_folder", "invalid_folder", "no_oauth"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=result.get("message", "Scheduler gagal dijalankan"))
    return {"success": True, **result}


@router.post("/scheduler/cleanup", summary="Sapu File Terupload (>= N Hari) Global Scheduler")
def cleanup_global_scheduler_files(
    retention_days: Optional[int] = Query(None, ge=1, le=365),
    db: Session = Depends(get_db),
    _: User = Depends(require_permission("youtube:upload"))
):
    """Menghapus file lokal yang sudah sukses terupload >= N hari pada folder global tanpa menghapus log DB."""
    service = YouTubeService(db)
    settings = service.get_settings(mask_secret=True)
    days_val = retention_days if retention_days is not None else int(settings.get("scheduler_auto_delete_days", "7") or "7")
    res = service.cleanup_uploaded_files(
        folder=settings.get("scheduler_folder", ""),
        retention_days=max(1, days_val),
        source_label="Global Scheduler",
    )
    if res.get("skipped"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=res.get("message", "Folder belum diatur atau tidak valid."))
    if res.get("deleted_count", 0) > 0:
        total_del = int(settings.get("scheduler_deleted_count", "0") or "0") + res["deleted_count"]
        service.yt_dal.set_settings({
            "scheduler_last_cleanup_at": res["cleaned_at"],
            "scheduler_deleted_count": str(total_del)
        })
    return {"success": True, **res}


# =========================================================================
# 3B. MULTI-SCHEDULER PROFILES (SINKRON DENGAN SMART SCHEDULER)
# =========================================================================

@router.get("/schedulers", summary="Daftar Profil Multi-Scheduler YouTube")
def list_youtube_schedulers(
    db: Session = Depends(get_db),
    _: User = Depends(require_permission("youtube:view"))
):
    """Mengambil semua profil YouTube Scheduler (sinkron 2 arah dengan Smart Scheduler)."""
    return YouTubeService(db).list_youtube_schedules()


@router.post("/schedulers", summary="Buat Profil Scheduler YouTube Baru")
def create_youtube_scheduler(
    payload: YouTubeScheduleProfileRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("youtube:upload"))
):
    service = YouTubeService(db)
    try:
        profile = service.create_youtube_schedule(payload.model_dump(), user_id=current_user.id)
        return {"success": True, "message": f"Profil scheduler '{profile['title']}' berhasil dibuat!", "profile": profile}
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))


@router.put("/schedulers/{schedule_id}", summary="Update Profil Scheduler YouTube")
def update_youtube_scheduler(
    schedule_id: int,
    payload: YouTubeScheduleProfileRequest,
    db: Session = Depends(get_db),
    _: User = Depends(require_permission("youtube:upload"))
):
    service = YouTubeService(db)
    try:
        profile = service.update_youtube_schedule(schedule_id, payload.model_dump(exclude_unset=True))
        return {"success": True, "message": f"Profil scheduler '{profile['title']}' berhasil diperbarui!", "profile": profile}
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))


@router.delete("/schedulers/{schedule_id}", summary="Hapus Profil Scheduler YouTube")
def delete_youtube_scheduler(
    schedule_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_permission("youtube:upload"))
):
    ok = YouTubeService(db).delete_youtube_schedule(schedule_id)
    if not ok:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Profil scheduler tidak ditemukan")
    return {"success": True, "message": "Profil scheduler dihapus (riwayat log DB tetap utuh)."}


@router.post("/schedulers/{schedule_id}/run-now", summary="Jalankan 1 Profil Scheduler YouTube Sekarang")
def run_youtube_scheduler_profile(
    schedule_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_permission("youtube:upload"))
):
    from app.dal.schedule_dal import ScheduleDAL
    sc = ScheduleDAL(db).get_by_id(schedule_id)
    if not sc or (sc.type != "youtube" and sc.action_type != "youtube_upload"):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Profil scheduler YouTube tidak ditemukan")
    result = YouTubeService(db).run_schedule_profile(sc, force=True)
    if result.get("error"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=result["error"])
    if result.get("skipped") and result.get("reason") in ("no_folder", "invalid_folder", "no_oauth"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=result.get("message", "Scheduler gagal dijalankan"))
    return {"success": True, **result}


@router.post("/schedulers/{schedule_id}/cleanup", summary="Sapu File Terupload (>= N Hari) pada Profil")
def cleanup_youtube_scheduler_profile(
    schedule_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_permission("youtube:upload"))
):
    try:
        res = YouTubeService(db).cleanup_schedule_profile(schedule_id)
        if res.get("skipped"):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=res.get("message", "Pembersihan dilewati."))
        return {"success": True, **res}
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc))


@router.get("/browse", summary="Jelajahi Direktori Folder di Server / Linux")
def browse_server_folders(
    path: Optional[str] = Query(None, description="Path direktori yang ingin dibuka"),
    _: User = Depends(require_permission("youtube:view"))
):
    """Menampilkan daftar folder di server/container Linux agar user bisa memilih folder secara visual."""
    container_dir = os.getenv("SCHEDULER_CONTAINER_DIR", "/media/youtube").strip() or "/media/youtube"
    host_fs_mount = os.getenv("HOST_FS_MOUNT", "/host_fs")

    # Kumpulkan shortcut folder awal yang tersedia
    candidate_roots = [
        ("Folder YouTube Mount", container_dir),
        ("Host Linux Root (/)", host_fs_mount),
        ("Folder Uploads Server", str(Path("uploads").resolve())),
        ("Data Media (/DATA)", "/DATA"),
        ("Media (/media)", "/media"),
        ("Home User", str(Path.home())),
    ]
    roots = []
    seen_roots = set()
    for label, rpath in candidate_roots:
        p = Path(rpath)
        if p.exists() and p.is_dir():
            resolved_str = str(p.resolve())
            if resolved_str not in seen_roots:
                seen_roots.add(resolved_str)
                roots.append({"label": label, "path": resolved_str})

    if path and path.strip():
        target = _resolve_scheduler_path(path, expect_dir=True)
    elif roots:
        target = Path(roots[0]["path"])
    else:
        target = Path("/" if os.name != "nt" else Path.home())

    resolved_target = target.resolve()
    parent_path = str(resolved_target.parent) if resolved_target.parent != resolved_target else None

    folders = []
    video_count = 0
    try:
        for entry in sorted(resolved_target.iterdir(), key=lambda p: p.name.lower()):
            if entry.name.startswith("."):
                continue
            try:
                if entry.is_dir():
                    folders.append({
                        "name": entry.name,
                        "path": str(entry.resolve())
                    })
                elif entry.is_file() and entry.suffix.lower() in VIDEO_EXTENSIONS:
                    video_count += 1
            except PermissionError:
                continue
    except PermissionError:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Izin ditolak saat membuka folder: {resolved_target}"
        )

    return {
        "success": True,
        "current_path": str(resolved_target),
        "parent_path": parent_path,
        "video_count": video_count,
        "roots": roots,
        "folders": folders
    }

# =========================================================================
# 4. BACKWARD COMPATIBILITY
# =========================================================================

@router.post("/queue", summary="Tambahkan Video ke Antrean Upload YouTube")
def queue_video(
    payload: QueueUploadRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("youtube:upload"))
):
    service = YouTubeService(db)
    job = service.queue_upload(
        user_id=current_user.id,
        video_id=payload.video_id,
        title=payload.title,
        description=payload.description,
        tags=payload.tags,
        privacy_status=payload.privacy_status,
        category_id=payload.category_id
    )
    return {
        "message": "Video berhasil ditambahkan ke antrean YouTube!",
        "job": {
            "id": job.id,
            "title": job.title,
            "status": job.status,
            "progress": job.progress_percentage
        }
    }

@router.post("/{upload_id}/publish", summary="Jalankan Proses Publish YouTube")
def publish_video(
    upload_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_permission("youtube:upload"))
):
    service = YouTubeService(db)
    try:
        job = service.simulate_publish(upload_id)
        return {
            "message": "Video berhasil dipublikasikan ke YouTube!",
            "youtube_url": job.youtube_url,
            "status": job.status
        }
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
