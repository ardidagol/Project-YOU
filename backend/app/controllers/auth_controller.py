"""
Authentication Controller (AuthController)
==========================================
Mengatur endpoint API untuk Registrasi, Login, dan Profil Pengguna saat ini.
"""

import os
import secrets
import smtplib
import threading
import time
from email.message import EmailMessage
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr
from typing import Optional, Dict, Any
from sqlalchemy import func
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
    confirm_password: Optional[str] = None

class ForgotPasswordRequest(BaseModel):
    identifier: str

class ResetPasswordWithCodeRequest(BaseModel):
    identifier: str
    reset_code: str
    new_password: str
    confirm_password: str

# Penyimpanan sementara kode OTP lupa password di memori (berlaku 15 menit)
_RESET_CODES: Dict[int, Dict[str, Any]] = {}
_RESET_CODES_LOCK = threading.Lock()

def _find_user_by_identifier(db: Session, identifier: str) -> Optional[User]:
    clean = (identifier or "").strip().lower()
    if not clean:
        return None
    return db.query(User).filter(
        (func.lower(User.username) == clean) | (func.lower(User.email) == clean)
    ).first()

def _send_reset_email_if_configured(to_email: str, username: str, code: str) -> bool:
    smtp_host = os.getenv("SMTP_HOST", "").strip()
    smtp_user = os.getenv("SMTP_USER", "").strip()
    smtp_pass = os.getenv("SMTP_PASS", "").strip()
    if not smtp_host or not smtp_user or not smtp_pass or not to_email:
        return False
    smtp_port = int(os.getenv("SMTP_PORT", "587") or "587")
    msg = EmailMessage()
    msg["Subject"] = "Project YOU - Kode Reset Password"
    msg["From"] = os.getenv("SMTP_FROM", smtp_user)
    msg["To"] = to_email
    msg.set_content(
        f"Halo {username},\n\n"
        f"Kode verifikasi reset password akun Project YOU Anda adalah: {code}\n"
        "Kode berlaku selama 15 menit. Abaikan pesan ini jika Anda tidak memintanya."
    )
    try:
        with smtplib.SMTP(smtp_host, smtp_port, timeout=10) as server:
            server.starttls()
            server.login(smtp_user, smtp_pass)
            server.send_message(msg)
        return True
    except Exception as exc:
        print(f" ⚠️ [FORGOT PASSWORD] Gagal kirim email SMTP: {exc}")
        return False

@router.post("/forgot-password", summary="Minta Kode Reset Lupa Password")
def forgot_password(payload: ForgotPasswordRequest, db: Session = Depends(get_db)):
    """
    Membuat kode verifikasi 6 digit (berlaku 15 menit) untuk reset password.
    Dikirim via email jika SMTP dikonfigurasi, dan dicetak ke log server Docker.
    """
    user = _find_user_by_identifier(db, payload.identifier)
    email_sent = False
    if user and user.is_active:
        code = f"{secrets.randbelow(900000) + 100000}"
        with _RESET_CODES_LOCK:
            _RESET_CODES[user.id] = {
                "code": code,
                "expires_at": time.time() + 900,
                "attempts": 0,
            }
        email_sent = _send_reset_email_if_configured(user.email, user.username, code)
        print("=" * 60)
        print(f" 🔑 [FORGOT PASSWORD] User: @{user.username} ({user.email})")
        print(f" 🔐 Kode Reset Password: {code} (berlaku 15 menit)")
        print("=" * 60)

    return {
        "message": (
            "Jika akun terdaftar, kode reset 6 digit telah dibuat. "
            + ("Cek kotak masuk email Anda." if email_sent else "Cek log server (`docker logs projectyou_backend`) untuk melihat kode 6 digit.")
        ),
        "email_sent": email_sent
    }

@router.post("/reset-password", summary="Reset Password Menggunakan Kode Verifikasi")
def reset_password_with_code(payload: ResetPasswordWithCodeRequest, db: Session = Depends(get_db)):
    """Memvalidasi kode reset 6 digit dan konfirmasi password baru, lalu memperbarui password."""
    from app.core.security import hash_password
    if payload.new_password != payload.confirm_password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Konfirmasi password tidak cocok!"
        )
    if len(payload.new_password.strip()) < 4:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password baru minimal 4 karakter!"
        )

    user = _find_user_by_identifier(db, payload.identifier)
    if not user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Kode reset tidak valid atau kedaluwarsa!")

    with _RESET_CODES_LOCK:
        entry = _RESET_CODES.get(user.id)
        if not entry or time.time() > entry["expires_at"]:
            _RESET_CODES.pop(user.id, None)
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Kode reset sudah kedaluwarsa. Silakan minta ulang.")
        if entry["attempts"] >= 5:
            _RESET_CODES.pop(user.id, None)
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Terlalu banyak percobaan salah. Minta kode baru.")
        if entry["code"] != payload.reset_code.strip():
            entry["attempts"] += 1
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Kode reset salah!")
        _RESET_CODES.pop(user.id, None)

    user.hashed_password = hash_password(payload.new_password.strip())
    db.commit()
    return {"message": f"Password untuk akun '{user.username}' berhasil direset! Silakan login dengan password baru."}

@router.post("/change-password", summary="Ubah Password Akun Sendiri")
def change_password(
    payload: ChangePasswordRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Endpoint Ubah Password Pengguna yang Sedang Login:
    Memverifikasi password lama, konfirmasi password baru, dan mengupdate ke password baru.
    """
    from app.core.security import verify_password, hash_password
    if not verify_password(payload.old_password, current_user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password lama salah!"
        )
    if payload.confirm_password is not None and payload.new_password != payload.confirm_password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Konfirmasi password baru tidak cocok!"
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
