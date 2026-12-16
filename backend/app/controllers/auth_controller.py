"""
Authentication Controller (AuthController)
==========================================
Mengatur endpoint API untuk Registrasi, Login, dan Profil Pengguna saat ini.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr
from typing import Optional
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.services.auth_service import AuthService
from app.services.rbac_service import RBACService
from app.models.entities import User

router = APIRouter(prefix="/auth", tags=["Autentikasi"])

# Skema Request Body (Pydantic DTO)
class LoginRequest(BaseModel):
    username: str
    password: str

class RegisterRequest(BaseModel):
    username: str
    email: EmailStr
    password: str
    full_name: Optional[str] = None

@router.post("/login", summary="Login Pengguna & Dapatkan Token JWT")
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    """
    Endpoint Login:
    Memverifikasi username & password, lalu mengembalikan token JWT.
    """
    auth_service = AuthService(db)
    user = auth_service.authenticate_user(payload.username, payload.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Username atau password salah!"
        )
    return auth_service.create_token_for_user(user)

@router.post("/register", summary="Registrasi Pengguna Baru")
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    """
    Endpoint Registrasi:
    Membuat akun pengguna baru dengan role default OPERATOR.
    """
    rbac_service = RBACService(db)
    try:
        user = rbac_service.create_user(
            username=payload.username,
            email=payload.email,
            password=payload.password,
            full_name=payload.full_name
        )
        auth_service = AuthService(db)
        return {
            "message": "Registrasi berhasil!",
            "user": {
                "id": user.id,
                "username": user.username,
                "email": user.email,
                "full_name": user.full_name
            }
        }
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

class ChangePasswordRequest(BaseModel):
    old_password: str
    new_password: str

@router.post("/change-password", summary="Ubah Password Akun Sendiri")
def change_password(
    payload: ChangePasswordRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Endpoint Ubah Password Pengguna yang Sedang Login:
    Memverifikasi password lama dan mengupdate ke password baru.
    """
    from app.core.security import verify_password, hash_password
    if not verify_password(payload.old_password, current_user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password lama salah!"
        )
    if len(payload.new_password) < 4:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password baru minimal 4 karakter!"
        )
    current_user.hashed_password = hash_password(payload.new_password)
    db.commit()
    return {"message": "Password akun Anda berhasil diperbarui!"}

@router.get("/me", summary="Ambil Profil Pengguna Saat Ini")
def get_me(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    Endpoint Profil:
    Mengambil data user yang sedang login beserta daftar roles dan hak aksesnya.
    """
    auth_service = AuthService(db)
    permissions = auth_service.get_user_permissions(current_user)
    roles = [r.name for r in current_user.roles]

    return {
        "id": current_user.id,
        "username": current_user.username,
        "email": current_user.email,
        "full_name": current_user.full_name,
        "roles": roles,
        "permissions": permissions
    }
