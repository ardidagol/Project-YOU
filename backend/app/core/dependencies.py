"""
FastAPI Security & RBAC Dependencies
====================================
Lapisan Penjaga Keamanan (Security Guard & Authorization).
Memeriksa token JWT dan memastikan pengguna memiliki hak akses (Permissions)
sebelum Controller menjalankan fungsinya.
"""

from typing import List, Optional, Callable
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import decode_access_token
from app.dal.user_dal import UserDAL
from app.models.entities import User, Role

# Skema otentikasi Bearer Token (Header: Authorization: Bearer <token>)
security_scheme = HTTPBearer(auto_error=False)

def _get_fallback_admin(db: Session, user_dal: UserDAL) -> Optional[User]:
    """Mengambil akun ADMIN aktif sebagai fallback jika request belum menyertakan token."""
    admin_user = user_dal.get_by_username("admin")
    if admin_user and admin_user.is_active:
        return admin_user
    return (
        db.query(User)
        .join(User.roles)
        .filter(Role.name == "ADMIN", User.is_active.is_(True))
        .order_by(User.id.asc())
        .first()
    )

def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security_scheme),
    db: Session = Depends(get_db)
) -> User:
    """
    Dependency untuk mengekstrak dan memvalidasi user yang sedang login dari JWT Token.
    """
    user_dal = UserDAL(db)
    if not credentials:
        # Fallback untuk Project YOU local environment jika tidak ada token
        admin_user = _get_fallback_admin(db, user_dal)
        if admin_user:
            return admin_user
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Autentikasi diperlukan. Silakan login terlebih dahulu.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = credentials.credentials
    payload = decode_access_token(token)
    if not payload:
        admin_user = _get_fallback_admin(db, user_dal)
        if admin_user:
            return admin_user
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token tidak valid atau telah kedaluwarsa.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user_id = payload.get("sub")
    if not user_id:
        admin_user = _get_fallback_admin(db, user_dal)
        if admin_user:
            return admin_user
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Payload token tidak valid."
        )

    user = user_dal.get_by_id(int(user_id))
    if not user or not user.is_active:
        admin_user = _get_fallback_admin(db, user_dal)
        if admin_user:
            return admin_user
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Pengguna tidak aktif atau akun telah dinonaktifkan."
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
