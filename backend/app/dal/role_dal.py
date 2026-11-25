"""
Role & Permission Data Access Layer (RoleDAL)
=============================================
Mengatur operasi database untuk Role dan Permission dalam arsitektur RBAC.
"""

from typing import Optional, List
from sqlalchemy.orm import Session
from app.dal.base_dal import BaseDAL
from app.models.entities import Role, Permission

class RoleDAL(BaseDAL[Role]):
    def __init__(self, db: Session):
        super().__init__(Role, db)

    def get_by_name(self, name: str) -> Optional[Role]:
        """Mencari role berdasarkan nama (contoh: 'ADMIN', 'OPERATOR')."""
        return self.db.query(Role).filter(Role.name == name).first()

    def get_all_permissions(self) -> List[Permission]:
        """Mengambil seluruh daftar hak akses (permissions) yang terdaftar."""
        return self.db.query(Permission).order_by(Permission.module, Permission.code).all()

    def get_permission_by_id(self, permission_id: int) -> Optional[Permission]:
        """Mencari objek permission berdasarkan ID."""
        return self.db.query(Permission).filter(Permission.id == permission_id).first()

    def get_permission_by_code(self, code: str) -> Optional[Permission]:
        """Mencari permission berdasarkan kode aksi (contoh: 'video:edit')."""
        return self.db.query(Permission).filter(Permission.code == code).first()

    def sync_role_permissions(self, role: Role, permissions: List[Permission]) -> Role:
        """Menyelaraskan daftar hak akses suatu Role."""
        role.permissions = permissions
        self.db.commit()
        self.db.refresh(role)
        return role
