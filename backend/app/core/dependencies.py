"""
FastAPI Security & RBAC Dependencies
====================================
Lapisan Penjaga Keamanan (Security Guard & Authorization).
Memeriksa token JWT dan memastikan pengguna memiliki hak akses (Permissions)
sebelum Controller menjalankan fungsinya.
"""

from datetime import datetime
from typing import List, Optional, Callable
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from app.config import settings
from app.core.database import get_db
from app.core.security import decode_access_token
from app.dal.user_dal import UserDAL
from app.models.entities import User, AuthSession

# Skema otentikasi Bearer Token (Header: Authorization: Bearer <token>)
security_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security_scheme),
    db: Session = Depends(get_db)
) -> User:
    """
    Dependency untuk memvalidasi token JWT & sesi aktif (tanpa fallback anonim).
    Menolak token yang kosong, tidak valid, dicabut, atau melewati batas idle timeout.
    """
    if not credentials or not credentials.credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Autentikasi diperlukan. Silakan login terlebih dahulu.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    payload = decode_access_token(credentials.credentials)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Sesi login kedaluwarsa atau token tidak valid. Silakan masuk kembali.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user_id = payload.get("sub")
    if not user_id or not str(user_id).isdigit():
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Payload token tidak valid.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Validasi AuthSession & batas waktu tidak aktif (Idle Timeout)
    jti = payload.get("jti")
    if jti:
        session_row = db.query(AuthSession).filter(AuthSession.session_id == jti).first()
        now = datetime.utcnow()
        if not session_row or session_row.revoked or now > session_row.expires_at:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Sesi login telah berakhir atau telah keluar. Silakan login kembali.",
                headers={"WWW-Authenticate": "Bearer"},
            )
        idle_limit_secs = max(60, int(settings.SESSION_IDLE_TIMEOUT_MINUTES) * 60)
        idle_elapsed = (now - session_row.last_activity_at).total_seconds()
        if idle_elapsed > idle_limit_secs:
            session_row.revoked = True
            db.commit()
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=f"Sesi login terputus otomatis karena tidak aktif selama {settings.SESSION_IDLE_TIMEOUT_MINUTES} menit.",
                headers={"WWW-Authenticate": "Bearer"},
            )
        # Perbarui timestamp aktivitas (sliding window tiap >= 30 detik agar ringan)
        if idle_elapsed >= 30:
            session_row.last_activity_at = now
            db.commit()

    user_dal = UserDAL(db)
    user = user_dal.get_by_id(int(user_id))
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Pengguna tidak aktif atau akun telah dinonaktifkan.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return user

def require_permission(permission_code: str) -> Callable:
    """
    Decorator Guard RBAC:
    Memastikan User yang mengakses endpoint memiliki Permission spesifik.
    Contoh: require_permission("video:edit")
    """
    def permission_checker(current_user: User = Depends(get_current_user)) -> User:
        user_permissions = set()
        for role in current_user.roles:
            # Role ADMIN memiliki akses dewa (bypass all permissions)
            if role.name.upper() == "ADMIN":
                return current_user
            for perm in role.permissions:
                user_permissions.add(perm.code)

        if permission_code not in user_permissions:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Akses Ditolak: Anda memerlukan hak akses '{permission_code}' untuk melakukan aksi ini."
            )
        return current_user

    return permission_checker
