"""
Project YOU - FastAPI Main Application
======================================
Aplikasi Web Backend dengan Arsitektur OOP:
Controller -> Service -> DAL (Data Access Layer) -> Database.

Dilengkapi:
- Sistem RBAC (Role-Based Access Control) Lengkap
- Modul Video Editor & AI Clipper Simulator
- Modul YouTube Publisher & Scheduler
- Modul Smart Home Studio & Scheduler Otomasi
"""

import sys
import asyncio
from pathlib import Path
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

# Tambahkan path root backend agar impor modul bekerja mulus
sys.path.insert(0, str(Path(__file__).resolve().parent))

from app.config import settings
from app.seed import seed_database
from app.core.database import SessionLocal
from app.services.youtube_service import YouTubeService
from app.controllers import (
    auth_router,
    rbac_router,
    video_router,
    youtube_router,
    home_router,
    clip_router,
    user_router
)

def _run_youtube_token_refresh_once():
    """Menjalankan pengecekan & auto-refresh token YouTube dalam sesi DB terpisah."""
    db = SessionLocal()
    try:
        service = YouTubeService(db)
        res = service.auto_refresh_if_needed()
        if res.get("refreshed"):
            print(" 🔄 [YOUTUBE AUTO-REFRESH] Access token YouTube berhasil diperbarui otomatis!")
    except Exception as exc:
        print(f" ⚠️ [YOUTUBE AUTO-REFRESH] Gagal memperbarui token: {exc}")
    finally:
        db.close()

async def _youtube_token_refresh_worker():
    """Background worker berkala setiap 5 menit untuk menjaga token YouTube tetap aktif."""
    await asyncio.sleep(5)
    while True:
        await asyncio.to_thread(_run_youtube_token_refresh_once)
        await asyncio.sleep(300)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Eksekusi saat aplikasi mulai berjalan:
    Otomatis membuat tabel, seeding akun default, dan menjalankan background auto-refresh token YouTube.
    """
    print("=" * 60)
    print(" 🚀 MEMULAI SERVER PROJECT YOU (PYTHON FASTAPI)")
    print("=" * 60)
    seed_database()
    print(" ✅ Database siap digunakan!")
    print(f" 📖 Dokumentasi Swagger API: http://localhost:8000/docs")
    refresh_task = asyncio.create_task(_youtube_token_refresh_worker())
    print(" 🔄 Background worker Auto-Refresh Token YouTube aktif (tiap 5 menit).")
    try:
        yield
    finally:
        refresh_task.cancel()
        try:
            await refresh_task
        except asyncio.CancelledError:
            pass
        print("🛑 Mematikan server...")

# Inisialisasi Aplikasi FastAPI
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Backend API untuk Video Clipper, YouTube Uploader, Smart Home & Otomasi dengan RBAC",
    lifespan=lifespan
)

# Konfigurasi CORS (Cross-Origin Resource Sharing) agar Nuxt Frontend dapat mengakses API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Izinkan semua origin (Localhost 3000, Docker, dll)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Static Files untuk menyajikan berkas video yang diunggah
app.mount("/uploads", StaticFiles(directory=str(settings.UPLOAD_DIR)), name="uploads")

# Pasang Router / Controller API
app.include_router(auth_router, prefix="/api")
app.include_router(user_router, prefix="/api")
app.include_router(rbac_router, prefix="/api")
app.include_router(home_router, prefix="/api")
app.include_router(clip_router, prefix="/api")
app.include_router(video_router, prefix="/api")
app.include_router(youtube_router, prefix="/api")

@app.get("/api/health", summary="Health Check API Kompatibel")
def api_health():
    return {
        "status": "ok",
        "app": "Project YOU",
        "db": "postgresql / sqlite fallback",
        "version": settings.APP_VERSION
    }


@app.get("/", summary="Health Check API")
def root_status():
    """Mengecek status server backend."""
    return {
        "status": "online",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "docs_url": "/docs",
        "message": "Backend Project YOU berjalan dengan normal!"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
