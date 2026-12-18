import os
from pathlib import Path
from pydantic_settings import BaseSettings

# Base Directory Project
BASE_DIR = Path(__file__).resolve().parent.parent

class Settings(BaseSettings):
    """
    Kelas Konfigurasi Aplikasi (OOP Style).
    Membaca environment variables atau menggunakan default value.
    Sangat mudah dipahami untuk pemula.
    """
    APP_NAME: str = "Project YOU"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True

    # Database Settings: Langsung terhubung ke PostgreSQL Docker
    DB_USER: str = os.getenv("POSTGRES_USER", "postgres")
    DB_PASSWORD: str = os.getenv("POSTGRES_PASSWORD", "postgres123")
    DB_HOST: str = os.getenv("POSTGRES_HOST", "postgres")
    DB_PORT: str = os.getenv("POSTGRES_PORT", "5432")
    DB_NAME: str = os.getenv("POSTGRES_DB", "projectyou_db")

    DATABASE_URL: str = os.getenv(
        "DATABASE_URL", 
        f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    )

    # Keamanan JWT (JSON Web Token) & Perlindungan Sesi / Brute Force
    SECRET_KEY: str = os.getenv("SECRET_KEY", "super-secret-key-project-you-2026-very-secure")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "480")) # Maks 8 jam per sesi
    SESSION_IDLE_TIMEOUT_MINUTES: int = int(os.getenv("SESSION_IDLE_TIMEOUT_MINUTES", "120")) # Putus jika idle 2 jam
    LOGIN_MAX_ATTEMPTS: int = int(os.getenv("LOGIN_MAX_ATTEMPTS", "5"))
    LOGIN_LOCKOUT_MINUTES: int = int(os.getenv("LOGIN_LOCKOUT_MINUTES", "15"))
    ALLOW_PUBLIC_REGISTER: bool = os.getenv("ALLOW_PUBLIC_REGISTER", "false").lower() == "true"

    # Folder Upload Video & Klip
    UPLOAD_DIR: Path = BASE_DIR / "uploads"
    VIDEO_DIR: Path = BASE_DIR / "uploads" / "videos"
    CLIP_DIR: Path = BASE_DIR / "uploads" / "clips"

    class Config:
        env_file = ".env"
        extra = "ignore"

settings = Settings()

# Buat direktori upload secara otomatis jika belum ada
settings.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
settings.VIDEO_DIR.mkdir(parents=True, exist_ok=True)
settings.CLIP_DIR.mkdir(parents=True, exist_ok=True)
