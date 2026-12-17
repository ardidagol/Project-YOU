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
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.dependencies import require_permission, get_current_user
from app.services.youtube_service import YouTubeService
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

class QueueUploadRequest(BaseModel):
    video_id: Optional[int] = None
    title: str
    description: str
    tags: str
    privacy_status: str = "unlisted"
    category_id: str = "28"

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
    _: User = Depends(require_permission("youtube:upload"))
):
    """Menyimpan key-value pengaturan format, scheduler, dan Google OAuth."""
    service = YouTubeService(db)
    return service.save_settings(payload)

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
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("youtube:upload"))
):
    """Mengunggah file video dari klien, lalu mentransfernya ke YouTube via Google API."""
    upload_dir = Path("uploads/temp")
    upload_dir.mkdir(parents=True, exist_ok=True)
    tmp_path = upload_dir / f"yt_{file.filename}"

    try:
        with open(tmp_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        service = YouTubeService(db)
        meta = {
            "title": title,
            "description": description,
            "tags": tags,
            "privacy": privacy,
            "category": category
        }
        result = service.upload_to_youtube(str(tmp_path), override_meta=meta, user_id=current_user.id)
        return {"success": True, **result}
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    finally:
        if tmp_path.exists():
            try:
                os.remove(tmp_path)
            except Exception:
                pass

def _resolve_case_insensitive_posix(path_obj: Path) -> Optional[Path]:
    """Mencoba mencocokkan segmen path secara case-insensitive di Linux (misal /media/Youtube -> /media/youtube)."""
    parts = path_obj.parts
    if not parts or parts[0] != "/":
        return None
    current = Path("/")
    for part in parts[1:]:
        nxt = current / part
        if nxt.exists():
            current = nxt
            continue
        if not current.is_dir():
            return None
        match = next((p for p in current.iterdir() if p.name.lower() == part.lower()), None)
        if not match:
            return None
        current = match
    return current


def _resolve_scheduler_path(raw_path: str, expect_dir: bool = True) -> Path:
    """
    Menyelesaikan path folder/file Linux & Windows termasuk path host Docker
    yang di-mount via SCHEDULER_HOST_DIR -> SCHEDULER_CONTAINER_DIR (/media/youtube).
    """
    clean = raw_path.strip().strip('"').strip("'")
    if not clean:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Path folder tidak boleh kosong.")

    candidate = Path(clean).expanduser()
    if candidate.exists() and (candidate.is_dir() if expect_dir else candidate.is_file()):
        return candidate

    # Fallback case-insensitive untuk path POSIX (Linux case-sensitive)
    ci_candidate = _resolve_case_insensitive_posix(candidate)
    if ci_candidate and (ci_candidate.is_dir() if expect_dir else ci_candidate.is_file()):
        return ci_candidate

    # Petakan path host Linux (SCHEDULER_HOST_DIR) ke path mount dalam container (/media/youtube)
    host_dir = os.getenv("SCHEDULER_HOST_DIR", "").strip().replace("\\", "/").rstrip("/")
    container_dir = os.getenv("SCHEDULER_CONTAINER_DIR", "/media/youtube").strip() or "/media/youtube"
    clean_posix = clean.replace("\\", "/").rstrip("/")

    if host_dir and (clean_posix.lower() == host_dir.lower() or clean_posix.lower().startswith(host_dir.lower() + "/")):
        rel = clean_posix[len(host_dir):].lstrip("/")
        mapped = Path(container_dir) / rel if rel else Path(container_dir)
        if mapped.exists() and (mapped.is_dir() if expect_dir else mapped.is_file()):
            return mapped
        ci_mapped = _resolve_case_insensitive_posix(mapped)
        if ci_mapped and (ci_mapped.is_dir() if expect_dir else ci_mapped.is_file()):
            return ci_mapped

    # Jika host Linux di-mount ke /host_fs (misal: - /:/host_fs:ro)
    host_fs_root = Path(os.getenv("HOST_FS_MOUNT", "/host_fs"))
    if clean_posix.startswith("/") and host_fs_root.exists() and host_fs_root.is_dir():
        host_candidate = host_fs_root / clean_posix.lstrip("/")
        if host_candidate.exists() and (host_candidate.is_dir() if expect_dir else host_candidate.is_file()):
            return host_candidate
        ci_host = _resolve_case_insensitive_posix(host_candidate)
        if ci_host and (ci_host.is_dir() if expect_dir else ci_host.is_file()):
            return ci_host

    if expect_dir:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=(
                f"Folder '{clean}' tidak ditemukan di dalam server/container. "
                f"Gunakan path container '{container_dir}' atau '/app/uploads' "
                "(atau sesuaikan volume mount di docker-compose.yml)."
            ),
        )
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"File tidak ditemukan: '{clean}'")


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
    found_files = []
    video_extensions = {".mp4", ".mov", ".mkv", ".webm", ".avi", ".ts", ".flv"}

    for entry in sorted(target_dir.iterdir(), key=lambda p: p.name.lower()):
        if entry.is_file() and entry.suffix.lower() in video_extensions:
            try:
                size = entry.stat().st_size
            except Exception:
                size = 0
            found_files.append({
                "fileName": entry.name,
                "filePath": str(entry.resolve()),
                "size": size,
                "isUploaded": False
            })

    return {
        "success": True,
        "folder": folder,
        "resolved_path": str(target_dir.resolve()),
        "count": len(found_files),
        "files": found_files
    }


@router.get("/browse", summary="Jelajahi Direktori Folder di Server / Linux")
def browse_server_folders(
    path: Optional[str] = Query(None, description="Path direktori yang ingin dibuka"),
    _: User = Depends(require_permission("youtube:view"))
):
    """Menampilkan daftar folder di server/container Linux agar user bisa memilih folder secara visual."""
    video_extensions = {".mp4", ".mov", ".mkv", ".webm", ".avi", ".ts", ".flv"}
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
                elif entry.is_file() and entry.suffix.lower() in video_extensions:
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
