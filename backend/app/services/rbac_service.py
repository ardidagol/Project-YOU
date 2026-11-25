"""
RBAC Service (RBACService)
==========================
Lapisan Logika Bisnis untuk Role-Based Access Control.
Mengatur manajemen User, Role, dan Hak Akses (Permissions).
"""

from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from app.dal.user_dal import UserDAL
from app.dal.role_dal import RoleDAL
from app.core.security import hash_password
from app.models.entities import User, Role, Permission

class RBACService:
    def __init__(self, db: Session):
        self.db = db
        self.user_dal = UserDAL(db)
        self.role_dal = RoleDAL(db)

    def list_users(self) -> List[Dict[str, Any]]:
        """Mengambil daftar user lengkap dengan roles dan hak aksesnya."""
        users = self.user_dal.get_all()
        result = []
        for u in users:
            permissions = set()
            for r in u.roles:
                for p in r.permissions:
                    permissions.add(p.code)
            result.append({
                "id": u.id,
                "username": u.username,
                "email": u.email,
                "full_name": u.full_name,
                "is_active": u.is_active,
                "roles": [{"id": r.id, "name": r.name, "description": r.description} for r in u.roles],
                "permissions": sorted(list(permissions)),
                "created_at": u.created_at.isoformat() if u.created_at else None
            })
        return result

    def create_user(self, username: str, email: str, password: str, full_name: Optional[str] = None, role_ids: Optional[List[int]] = None) -> User:
        """Membuat user baru dengan password terenkripsi dan role default."""
        if self.user_dal.get_by_username(username):
            raise ValueError(f"Username '{username}' sudah digunakan!")
        if self.user_dal.get_by_email(email):
            raise ValueError(f"Email '{email}' sudah terdaftar!")

        new_user = User(
            username=username,
            email=email,
            full_name=full_name or username.capitalize(),
            hashed_password=hash_password(password),
            is_active=True
        )

        # Tambahkan roles
        if role_ids:
            for rid in role_ids:
                role = self.role_dal.get_by_id(rid)
                if role:
                    new_user.roles.append(role)
        else:
            # Default role: OPERATOR / VIEWER
            viewer_role = self.role_dal.get_by_name("OPERATOR") or self.role_dal.get_by_name("VIEWER")
            if viewer_role:
                new_user.roles.append(viewer_role)

        return self.user_dal.create(new_user)

    def update_user_roles(self, user_id: int, role_ids: List[int]) -> User:
        """Mengatur daftar role seorang user."""
        user = self.user_dal.get_by_id(user_id)
        if not user:
            raise ValueError("User tidak ditemukan!")
        
        target_roles = []
        for rid in role_ids:
            role = self.role_dal.get_by_id(rid)
            if role:
                target_roles.append(role)
                
        return self.user_dal.set_roles(user, target_roles)

    def toggle_user_status(self, user_id: int) -> User:
        """Mengaktifkan atau menonaktifkan akun user."""
        user = self.user_dal.get_by_id(user_id)
        if not user:
            raise ValueError("User tidak ditemukan!")
        user.is_active = not user.is_active
        return self.user_dal.update(user)

    def delete_user(self, user_id: int) -> bool:
        """Menghapus user."""
        return self.user_dal.delete(user_id)

    def list_roles(self) -> List[Dict[str, Any]]:
        """Mengambil seluruh data Role beserta Permissions di dalamnya."""
        roles = self.role_dal.get_all()
        return [
            {
                "id": r.id,
                "name": r.name,
                "description": r.description,
                "permissions": [{"id": p.id, "code": p.code, "name": p.name, "module": p.module} for p in r.permissions]
            }
            for r in roles
        ]

    def list_permissions(self) -> List[Permission]:
        """Mengambil seluruh daftar permission di sistem."""
        return self.role_dal.get_all_permissions()

    def update_role_permissions(self, role_id: int, permission_ids: List[int]) -> Role:
        """Menghubungkan sekumpulan permissions ke suatu Role."""
        role = self.role_dal.get_by_id(role_id)
        if not role:
            raise ValueError("Role tidak ditemukan!")

        target_perms = []
        for pid in permission_ids:
            p = self.role_dal.get_permission_by_id(pid)
            if p:
                target_perms.append(p)

        return self.role_dal.sync_role_permissions(role, target_perms)
