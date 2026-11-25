"""
RBAC Controller (RBACController)
================================
Endpoint API untuk manajemen Pengguna, Role, dan Hak Akses (Permissions).
Dilindungi secara ketat oleh Guard RBAC `require_permission`.
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.dependencies import require_permission, get_current_user
from app.services.rbac_service import RBACService
from app.models.entities import User

router = APIRouter(prefix="/rbac", tags=["Manajemen RBAC"])

class CreateUserDto(BaseModel):
    username: str
    email: EmailStr
    password: str
    full_name: Optional[str] = None
    role_ids: List[int]

class UpdateUserRolesDto(BaseModel):
    role_ids: List[int]

class UpdateRolePermissionsDto(BaseModel):
    permission_ids: List[int]

@router.get("/users", summary="Daftar Semua Pengguna")
def get_users(
    db: Session = Depends(get_db),
    _: User = Depends(require_permission("rbac:view"))
):
    """Mengambil daftar seluruh pengguna beserta roles dan hak aksesnya."""
    service = RBACService(db)
    return service.list_users()

@router.post("/users", summary="Tambah Pengguna Baru dengan Role")
def create_user(
    dto: CreateUserDto,
    db: Session = Depends(get_db),
    _: User = Depends(require_permission("rbac:manage"))
):
    """Admin membuat pengguna baru dan langsung menentukan role-nya."""
    service = RBACService(db)
    try:
        user = service.create_user(
            username=dto.username,
            email=dto.email,
            password=dto.password,
            full_name=dto.full_name,
            role_ids=dto.role_ids
        )
        return {"message": "Pengguna berhasil dibuat!", "id": user.id, "username": user.username}
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

@router.put("/users/{user_id}/roles", summary="Perbarui Role Pengguna")
def update_user_roles(
    user_id: int,
    dto: UpdateUserRolesDto,
    db: Session = Depends(get_db),
    _: User = Depends(require_permission("rbac:manage"))
):
    """Mengubah role pengguna (misal dari Operator ke Admin)."""
    service = RBACService(db)
    try:
        user = service.update_user_roles(user_id, dto.role_ids)
        return {"message": "Role pengguna berhasil diperbarui!", "roles": [r.name for r in user.roles]}
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

@router.put("/users/{user_id}/toggle-status", summary="Aktifkan / Nonaktifkan User")
def toggle_user_status(
    user_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_permission("rbac:manage"))
):
    """Mengaktifkan atau membekukan akun user."""
    service = RBACService(db)
    try:
        user = service.toggle_user_status(user_id)
        return {"message": "Status berhasil diubah!", "is_active": user.is_active}
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

@router.delete("/users/{user_id}", summary="Hapus Pengguna")
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_permission("rbac:manage"))
):
    """Menghapus pengguna dari sistem."""
    service = RBACService(db)
    success = service.delete_user(user_id)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Pengguna tidak ditemukan!")
    return {"message": "Pengguna berhasil dihapus!"}

@router.get("/roles", summary="Daftar Seluruh Role & Permissions")
def get_roles(
    db: Session = Depends(get_db),
    _: User = Depends(require_permission("rbac:view"))
):
    """Melihat matriks Role dan daftar hak aksesnya."""
    service = RBACService(db)
    return service.list_roles()

@router.get("/permissions", summary="Daftar Seluruh Hak Akses Sistem")
def get_permissions(
    db: Session = Depends(get_db),
    _: User = Depends(require_permission("rbac:view"))
):
    """Mengambil master data Permissions."""
    service = RBACService(db)
    perms = service.list_permissions()
    return [{"id": p.id, "code": p.code, "name": p.name, "module": p.module, "description": p.description} for p in perms]

@router.put("/roles/{role_id}/permissions", summary="Ubah Hak Akses pada Role")
def update_role_permissions(
    role_id: int,
    dto: UpdateRolePermissionsDto,
    db: Session = Depends(get_db),
    _: User = Depends(require_permission("rbac:manage"))
):
    """Memperbarui permissions suatu role."""
    service = RBACService(db)
    try:
        role = service.update_role_permissions(role_id, dto.permission_ids)
        # pyrefly: ignore[bad-argument-type]
        return {"message": f"Hak akses role '{role.name}' berhasil diperbarui!", "permissions_count": len(role.permissions)}
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
