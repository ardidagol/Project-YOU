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
    confirm_password: Optional[str] = None
    full_name: Optional[str] = None
    role_ids: List[int]

class UpdateUserRolesDto(BaseModel):
    role_ids: List[int]

class UpdateRolePermissionsDto(BaseModel):
    permission_ids: List[int]

class ResetUserPasswordDto(BaseModel):
    new_password: str
    confirm_password: Optional[str] = None

class UpdateUserFullDto(BaseModel):
    username: Optional[str] = None
    email: Optional[EmailStr] = None
    full_name: Optional[str] = None
    role_id: Optional[int] = None
    is_active: Optional[bool] = None
    password: Optional[str] = None
    confirm_password: Optional[str] = None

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
    if dto.confirm_password is not None and dto.password != dto.confirm_password:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Konfirmasi password tidak cocok!")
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

@router.put("/users/{user_id}", summary="Perbarui Data Lengkap Pengguna (Edit Modal)")
def update_user_full(
    user_id: int,
    dto: UpdateUserFullDto,
    db: Session = Depends(get_db),
    _: User = Depends(require_permission("rbac:manage"))
):
    """
    Endpoint Edit Lengkap Pengguna via Modal Popup:
    Mengubah username, email, full_name, role, status aktif/nonaktif, dan password sekaligus.
    """
    from app.core.security import hash_password
    from app.models.entities import Role
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Pengguna tidak ditemukan!")

    # Cek duplikasi username jika diubah (termasuk perubahan huruf besar/kecil)
    if dto.username and dto.username.strip() != user.username:
        from sqlalchemy import func
        clean_username = dto.username.strip()
        dup = db.query(User).filter(func.lower(User.username) == clean_username.lower(), User.id != user_id).first()
        if dup:
            raise HTTPException(status_code=400, detail="Username sudah digunakan oleh akun lain!")
        user.username = clean_username

    # Cek duplikasi email jika diubah (case-insensitive)
    if dto.email and str(dto.email).strip().lower() != user.email.lower():
        from sqlalchemy import func
        clean_email = str(dto.email).strip()
        dup = db.query(User).filter(func.lower(User.email) == clean_email.lower(), User.id != user_id).first()
        if dup:
            raise HTTPException(status_code=400, detail="Email sudah digunakan oleh akun lain!")
        user.email = clean_email

    if dto.full_name is not None:
        user.full_name = dto.full_name
        user.display_name = dto.full_name

    if dto.is_active is not None:
        user.is_active = dto.is_active
        user.aktif = dto.is_active

    if dto.role_id is not None:
        role = db.query(Role).filter(Role.id == dto.role_id).first()
        if role:
            user.roles = [role]
            user.role = role.name.lower()

    if dto.password and dto.password.strip():
        clean_pw = dto.password.strip()
        if dto.confirm_password is not None and clean_pw != dto.confirm_password.strip():
            raise HTTPException(status_code=400, detail="Konfirmasi password tidak cocok!")
        if len(clean_pw) < 4:
            raise HTTPException(status_code=400, detail="Password baru minimal 4 karakter!")
        user.hashed_password = hash_password(clean_pw)

    db.commit()
    db.refresh(user)
    return {
        "message": "Data pengguna berhasil diperbarui!",
        "user": {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "full_name": user.full_name,
            "is_active": user.is_active,
            "roles": [r.name for r in user.roles]
        }
    }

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

@router.put("/users/{user_id}/password", summary="Reset Password Pengguna")
def reset_user_password(
    user_id: int,
    dto: ResetUserPasswordDto,
    db: Session = Depends(get_db),
    _: User = Depends(require_permission("rbac:manage"))
):
    """Admin mengubah/mereset password pengguna."""
    from app.core.security import hash_password
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Pengguna tidak ditemukan!")
    if dto.confirm_password is not None and dto.new_password != dto.confirm_password:
        raise HTTPException(status_code=400, detail="Konfirmasi password tidak cocok!")
    if len(dto.new_password) < 4:
        raise HTTPException(status_code=400, detail="Password baru minimal 4 karakter!")
    user.hashed_password = hash_password(dto.new_password)
    db.commit()
    return {"message": f"Password untuk akun '{user.username}' berhasil diperbarui!"}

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
