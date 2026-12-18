"""
Authentication Service (AuthService)
====================================
Lapisan Logika Bisnis (Business Logic) untuk Autentikasi Pengguna.
Bertanggung jawab memverifikasi kredensial login, enkripsi password,
dan pembuatan JWT token lengkap dengan Roles & Permissions RBAC.
"""

import secrets
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, List
from sqlalchemy.orm import Session
from app.config import settings
from app.dal.user_dal import UserDAL
from app.dal.role_dal import RoleDAL
from app.core.security import verify_password, hash_password, create_access_token
from app.models.entities import User, AuthSession

class AuthService:
    def __init__(self, db: Session):
        self.db = db
        self.user_dal = UserDAL(db)
        self.role_dal = RoleDAL(db)

    def authenticate_user(self, username: str, password: str) -> Optional[User]:
        """Memeriksa username dan kebenaran password."""
        user = self.user_dal.get_by_username(username)
        if not user:
            return None
        if not verify_password(password, user.hashed_password):
            return None
        if not user.is_active:
            return None
        return user

    def get_user_permissions(self, user: User) -> List[str]:
        """Mengumpulkan seluruh kode hak akses (permissions) dari semua role milik user."""
        permission_codes = set()
        for role in user.roles:
            for perm in role.permissions:
                permission_codes.add(perm.code)
        return sorted(list(permission_codes))

    def create_token_for_user(self, user: User, ip_address: str = "") -> Dict[str, Any]:
        """Membuat token JWT + catatan AuthSession server untuk idle timeout & pencabutan."""
        permissions = self.get_user_permissions(user)
        roles = [r.name for r in user.roles]
        jti = secrets.token_urlsafe(24)
        now = datetime.utcnow()
        expires_at = now + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)

        session_row = AuthSession(
            session_id=jti,
            user_id=user.id,
            ip_address=(ip_address or "")[:64],
            last_activity_at=now,
            expires_at=expires_at,
            revoked=False,
        )
        self.db.add(session_row)
        user.last_login = now
        self.db.commit()

        token_payload = {
            "sub": str(user.id),
            "jti": jti,
            "username": user.username,
            "email": user.email,
            "roles": roles,
            "permissions": permissions
        }

        token = create_access_token(token_payload)
        return {
            "access_token": token,
            "token_type": "bearer",
            "idle_timeout_minutes": settings.SESSION_IDLE_TIMEOUT_MINUTES,
            "expires_in_minutes": settings.ACCESS_TOKEN_EXPIRE_MINUTES,
            "user": {
                "id": user.id,
                "username": user.username,
                "email": user.email,
                "full_name": user.full_name,
                "roles": roles,
                "permissions": permissions
            }
        }

    def revoke_session(self, session_id: Optional[str]) -> None:
        if not session_id:
            return
        row = self.db.query(AuthSession).filter(AuthSession.session_id == session_id).first()
        if row and not row.revoked:
            row.revoked = True
            self.db.commit()

    def revoke_all_user_sessions(self, user_id: int) -> None:
        self.db.query(AuthSession).filter(
            AuthSession.user_id == user_id,
            AuthSession.revoked.is_(False)
        ).update({"revoked": True}, synchronize_session=False)
        self.db.commit()
