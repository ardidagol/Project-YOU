"""
Database Entities (Models)
==========================
Definisi tabel database menggunakan SQLAlchemy ORM (Object Relational Mapping).
Setiap class di sini memetakan tabel di PostgreSQL / SQLite.
"""

from datetime import datetime
from typing import Optional
from sqlalchemy import Column, Integer, BigInteger, String, Boolean, DateTime, ForeignKey, Float, Text, Table, JSON
from sqlalchemy.orm import relationship
from app.core.database import Base

# =========================================================================
# RBAC PIVOT TABLES (Tabel Relasi Many-to-Many)
# =========================================================================

user_roles = Table(
    'user_roles',
    Base.metadata,
    Column('user_id', Integer, ForeignKey('users.id', ondelete="CASCADE"), primary_key=True),
    Column('role_id', Integer, ForeignKey('roles.id', ondelete="CASCADE"), primary_key=True)
)

role_permissions = Table(
    'role_permissions',
    Base.metadata,
    Column('role_id', Integer, ForeignKey('roles.id', ondelete="CASCADE"), primary_key=True),
    Column('permission_id', Integer, ForeignKey('permissions.id', ondelete="CASCADE"), primary_key=True)
)

# =========================================================================
# RBAC ENTITIES
# =========================================================================

class User(Base):
    """Model Pengguna Aplikasi."""
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    full_name = Column(String(100), nullable=True)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    
    # Kolom Tambahan Kompatibilitas Teras Studio
    display_name = Column(String(100), nullable=True)
    kode = Column(String(50), nullable=True)
    role = Column(String(50), default="creator")
    position = Column(String(255), nullable=True)
    avatar_text = Column(String(50), nullable=True)
    avatar_color = Column(String(20), default="#6366f1")
    aktif = Column(Boolean, default=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relasi Many-to-Many ke Role
    roles = relationship('Role', secondary=user_roles, back_populates='users', lazy="joined")
    # Relasi One-to-Many ke Video yang diunggah
    videos = relationship('Video', back_populates='owner', cascade="all, delete-orphan")

class Role(Base):
    """Model Role/Hak Akses (Admin, Editor, Operator, Viewer)."""
    __tablename__ = 'roles'

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), unique=True, nullable=False)
    description = Column(String(255), nullable=True)

    users = relationship('User', secondary=user_roles, back_populates='roles')
    permissions = relationship('Permission', secondary=role_permissions, back_populates='roles', lazy="joined")

class Permission(Base):
    """Model Hak Akses Spesifik (Contoh: video:upload, rbac:manage)."""
    __tablename__ = 'permissions'

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(80), unique=True, nullable=False) # e.g. "video:view", "video:edit"
    name = Column(String(100), nullable=False)
    module = Column(String(50), nullable=False) # e.g. "RBAC", "VIDEO", "YOUTUBE"
    description = Column(String(255), nullable=True)

    roles = relationship('Role', secondary=role_permissions, back_populates='permissions')

# =========================================================================
# VIDEO & AI CLIPPER ENTITIES
# =========================================================================

class Video(Base):
    """Model Video Utama yang diunggah."""
    __tablename__ = 'videos'

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id', ondelete="CASCADE"), nullable=False)
    title = Column(String(200), nullable=False)
    original_filename = Column(String(255), nullable=False)
    stored_filename = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    duration_seconds = Column(Float, default=0.0)
    file_size_mb = Column(Float, default=0.0)
    status = Column(String(50), default="ready") # ready, processing, error
    created_at = Column(DateTime, default=datetime.utcnow)

    owner = relationship('User', back_populates='videos')
    clips = relationship('VideoClip', back_populates='source_video', cascade="all, delete-orphan")
    youtube_jobs = relationship('YouTubeUpload', back_populates='video', cascade="all, delete-orphan")

class VideoClip(Base):
    """Model Hasil Potongan Video / AI Highlight Clip."""
    __tablename__ = 'video_clips'

    id = Column(Integer, primary_key=True, index=True)
    video_id = Column(Integer, ForeignKey('videos.id', ondelete="CASCADE"), nullable=False)
    title = Column(String(200), nullable=False)
    start_time = Column(Float, nullable=False)
    end_time = Column(Float, nullable=False)
    file_path = Column(String(500), nullable=True)
    ai_summary = Column(Text, nullable=True)
    virality_score = Column(Integer, default=85) # 0-100 skor prediksi AI Clipper
    status = Column(String(50), default="completed")
    created_at = Column(DateTime, default=datetime.utcnow)

    source_video = relationship('Video', back_populates='clips')

# =========================================================================
# YOUTUBE PUBLISHER ENTITIES
# =========================================================================

class YouTubeUpload(Base):
    """Model Antrean & Riwayat Publikasi Video ke YouTube."""
    __tablename__ = 'youtube_uploads'

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id', ondelete="CASCADE"), nullable=True)
    video_id = Column(Integer, ForeignKey('videos.id', ondelete="SET NULL"), nullable=True)
    youtube_id = Column(String(100), nullable=True)
    title = Column(String(300), nullable=False)
    description = Column(Text, nullable=True)
    tags = Column(String(500), nullable=True)
    category_id = Column(String(20), default="28") # 28 = Sci/Tech, 22 = People & Blogs
    privacy_status = Column(String(20), default="unlisted") # public, unlisted, private
    youtube_url = Column(String(255), nullable=True)
    file_name = Column(String(255), nullable=True)
    file_size = Column(BigInteger, default=0)
    status = Column(String(50), default="completed") # queued, uploading, completed, published, failed
    progress_percentage = Column(Integer, default=100)
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    video = relationship('Video', back_populates='youtube_jobs')

    @property
    def video_url(self) -> Optional[str]:
        return self.youtube_url or (f"https://youtu.be/{self.youtube_id}" if self.youtube_id else None)

    @video_url.setter
    def video_url(self, value: Optional[str]):
        # pyrefly: ignore[read-only]
        self.youtube_url = value

class YouTubeSetting(Base):
    """Pengaturan OAuth & Konfigurasi Scheduler YouTube."""
    __tablename__ = 'youtube_settings'

    key = Column(String(100), primary_key=True)
    value = Column(Text, nullable=True)

# =========================================================================
# TERAS STUDIO: SMART HOME, SCENES & LOGS ENTITIES
# =========================================================================

class SmartDevice(Base):
    """Model Perangkat Smart Home (Lampu, AC, Kipas, TV, dsb)."""
    __tablename__ = 'devices'

    id = Column(String(100), primary_key=True)
    name = Column(String(200), nullable=False)
    room = Column(String(100), nullable=False)
    type = Column(String(50), nullable=False) # light, ac, fan, tv, camera, gate
    state = Column(Boolean, default=False)
    brightness = Column(Integer, default=100)
    color = Column(String(20), default='#ffffff')
    temperature = Column(Float, default=0.0)
    ip_address = Column(String(100), nullable=True)
    icon = Column(String(50), default='Lightbulb')
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Scene(Base):
    """Model Preset Konfigurasi Suasana & Aksi Perangkat."""
    __tablename__ = 'scenes'

    id = Column(String(100), primary_key=True)
    name = Column(String(200), nullable=False)
    icon = Column(String(50), default='Sparkles')
    color = Column(String(20), default='#6366f1')
    description = Column(Text, nullable=True)
    device_actions = Column(JSON, default=list)
    created_at = Column(DateTime, default=datetime.utcnow)

class ActivityLog(Base):
    """Model Riwayat Aktivitas & Log Sistem."""
    __tablename__ = 'activity_logs'

    id = Column(Integer, primary_key=True, index=True)
    type = Column(String(50), nullable=False)
    message = Column(Text, nullable=False)
    device_id = Column(String(100), nullable=True)
    user_id = Column(Integer, nullable=True)
    meta = Column(JSON, default=dict)
    created_at = Column(DateTime, default=datetime.utcnow)

class Schedule(Base):
    """Model Jadwal Otomasi & Jadwal Konten Studio."""
    __tablename__ = 'schedules'

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    type = Column(String(50), default='home')
    description = Column(Text, nullable=True)
    cron = Column(String(100), nullable=True)
    scheduled_at = Column(DateTime, nullable=True)
    recurrence = Column(String(50), default='once')
    days = Column(JSON, default=list)
    action_type = Column(String(50), default='scene')
    action_payload = Column(JSON, default=dict)
    enabled = Column(Boolean, default=True)
    last_run = Column(DateTime, nullable=True)
    next_run = Column(DateTime, nullable=True)
    created_by = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

# =========================================================================
# TERAS STUDIO: AUTO-CLIP OPUS-STYLE JOBS & CLIPS
# =========================================================================

class ClipJob(Base):
    """Model Pekerjaan Antrean Potong Video Otomatis (Opus-style)."""
    __tablename__ = 'clip_jobs'

    id = Column(Integer, primary_key=True, index=True)
    original_file = Column(String(500), nullable=False)
    original_filename = Column(String(255), nullable=False)
    file_size = Column(BigInteger, default=0)
    status = Column(String(50), default='queued') # queued, processing, completed, failed
    mode = Column(String(50), default='auto')
    min_duration = Column(Float, default=15.0)
    max_duration = Column(Float, default=60.0)
    target_count = Column(Integer, default=5)
    clips = Column(JSON, default=list)
    progress = Column(Integer, default=0)
    error_message = Column(Text, nullable=True)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    clip_items = relationship('ClipItem', back_populates='job', cascade="all, delete-orphan")

class ClipItem(Base):
    """Model Klip Hasil Pemotongan Video."""
    __tablename__ = 'clips'

    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(Integer, ForeignKey('clip_jobs.id', ondelete='CASCADE'), nullable=False)
    clip_index = Column(Integer, default=0)
    start_time = Column(Float, nullable=False)
    end_time = Column(Float, nullable=False)
    duration = Column(Float, nullable=False)
    score = Column(Float, default=0.0)
    label = Column(String(100), nullable=True)
    file_path = Column(String(500), nullable=True)
    file_name = Column(String(255), nullable=True)
    file_size = Column(BigInteger, default=0)
    youtube_ready = Column(Boolean, default=False)
    uploaded_to_youtube = Column(Boolean, default=False)
    youtube_id = Column(String(100), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    job = relationship('ClipJob', back_populates='clip_items')


class AuthSession(Base):
    """Pelacakan sesi login aktif di server untuk batas waktu idle & pencabutan token."""
    __tablename__ = 'auth_sessions'

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String(64), unique=True, index=True, nullable=False)
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    ip_address = Column(String(64), nullable=True)
    last_activity_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    expires_at = Column(DateTime, nullable=False)
    revoked = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

