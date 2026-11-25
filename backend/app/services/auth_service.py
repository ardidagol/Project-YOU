"""
Authentication Service (AuthService)
====================================
Lapisan Logika Bisnis (Business Logic) untuk Autentikasi Pengguna.
Bertanggung jawab memverifikasi kredensial login, enkripsi password,
dan pembuatan JWT token lengkap dengan Roles & Permissions RBAC.
"""

from typing import Optional, Dict, Any, List
from sqlalchemy.orm import Session
from app.dal.user_dal import UserDAL
from app.dal.role_dal import RoleDAL
from app.core.security import verify_password, hash_password, create_access_token
from app.models.entities import User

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

    def create_token_for_user(self, user: User) -> Dict[str, Any]:
        """Membuat token JWT beserta info user dan izin RBAC."""
        permissions = self.get_user_permissions(user)
        roles = [r.name for r in user.roles]

        token_payload = {
            "sub": str(user.id),
            "username": user.username,
            "email": user.email,
            "roles": roles,
            "permissions": permissions
        }

        token = create_access_token(token_payload)
        return {
            "access_token": token,
            "token_type": "bearer",
            "user": {
                "id": user.id,
                "username": user.username,
                "email": user.email,
                "full_name": user.full_name,
                "roles": roles,
                "permissions": permissions
            }
        }
