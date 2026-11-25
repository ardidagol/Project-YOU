"""
Database Core Module
====================
Modul ini bertugas menghubungkan aplikasi Python dengan Database PostgreSQL.
Dirancang ramah pemula dengan penjelasan di setiap fungsinya.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from app.config import settings
import logging

logger = logging.getLogger(__name__)

# Base class deklaratif untuk seluruh Model Database
Base = declarative_base()

def init_engine():
    """
    Inisialisasi koneksi database langsung ke PostgreSQL (Docker Container).
    Aplikasi TIDAK menggunakan database lokal (seperti SQLite), melainkan
    langsung terhubung ke service PostgreSQL di Docker.
    """
    database_url = settings.DATABASE_URL
    print(f"[DATABASE] Menghubungkan langsung ke PostgreSQL Docker: {database_url.split('@')[-1] if '@' in database_url else database_url}")
    return create_engine(
        database_url,
        pool_pre_ping=True,
        pool_size=10,
        max_overflow=20
    )

engine = init_engine()

# Factory untuk membuat sesi transaksi database baru
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    """
    Dependency Injection untuk FastAPI Controller:
    Membuka koneksi database saat request datang,
    dan otomatis menutup koneksi setelah request selesai.
    """
    db: Session = SessionLocal()
    try:
        yield db
    finally:
        db.close()
