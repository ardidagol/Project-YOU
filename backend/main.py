"""
Project YOU - FastAPI Main Application
======================================
Aplikasi Web Backend dengan Arsitektur OOP:
Controller -> Service -> DAL (Data Access Layer) -> Database.

Dilengkapi:
- Sistem RBAC (Role-Based Access Control) Lengkap
- Modul Video Editor & AI Clipper Simulator
- Modul YouTube Publisher & Scheduler
- Modul Pemantau CCTV Rumah (Live Stream & Alarm Gerakan)
- Modul Pemantau Jaringan Rumah (Ping Test & Device Scanner)
"""

import sys
from pathlib import Path
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

# Tambahkan path root backend agar impor modul bekerja mulus
sys.path.insert(0, str(Path(__file__).resolve().parent))

from app.config import settings
from app.seed import seed_database
from app.controllers import (
    auth_router,
    rbac_router,
    video_router,
    youtube_router,
    cctv_router,
    network_router,
    home_router,
    clip_router,
    user_router
)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Eksekusi saat aplikasi mulai berjalan:
    Otomatis membuat tabel dan melakukan seeding akun default (Admin, Operator, Viewer).
    """
    print("=" * 60)
    print(" 🚀 MEMULAI SERVER PROJECT YOU (PYTHON FASTAPI)")
    print("=" * 60)
    seed_database()
    print(" ✅ Database siap digunakan!")
    print(f" 📖 Dokumentasi Swagger API: http://localhost:8000/docs")
    yield
    print("🛑 Mematikan server...")

# Inisialisasi Aplikasi FastAPI
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Backend API untuk Video Clipper, YouTube Uploader, CCTV Monitor, Network Monitor, Smart Home & Otomasi dengan RBAC",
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

# Static Files untuk menyajikan berkas video yang diunggah dan foto snapshot CCTV
app.mount("/uploads", StaticFiles(directory=str(settings.UPLOAD_DIR)), name="uploads")

# Pasang Router / Controller API
app.include_router(auth_router, prefix="/api")
app.include_router(user_router, prefix="/api")
app.include_router(rbac_router, prefix="/api")
app.include_router(home_router, prefix="/api")
app.include_router(clip_router, prefix="/api")
app.include_router(video_router, prefix="/api")
app.include_router(youtube_router, prefix="/api")
app.include_router(cctv_router, prefix="/api")
app.include_router(network_router, prefix="/api")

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
