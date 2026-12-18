"""
Authentication Controller (AuthController)
==========================================
Mengatur endpoint API untuk Registrasi, Login, dan Profil Pengguna saat ini.
"""

import base64
import io
import os
import secrets
import smtplib
import threading
import time
from email.message import EmailMessage
from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel, EmailStr
from typing import Optional, Dict, Any
from sqlalchemy import func
from sqlalchemy.orm import Session
from app.config import settings
from app.core.database import get_db
from app.core.dependencies import get_current_user, security_scheme
from app.core.security import decode_access_token
from app.dal.schedule_dal import ActivityLogDAL
from app.services.auth_service import AuthService
from app.services.rbac_service import RBACService
from app.models.entities import User

router = APIRouter(prefix="/auth", tags=["Autentikasi"])

# Penyimpanan CAPTCHA sekali pakai (TTL 5 menit) & pelacak brute-force per IP/username
_CAPTCHA_STORE: Dict[str, Dict[str, Any]] = {}
_CAPTCHA_LOCK = threading.Lock()
_CAPTCHA_CHARSET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"

_LOGIN_FAILURES: Dict[str, Dict[str, Any]] = {}
_LOGIN_LOCK = threading.Lock()

_FORGOT_RATE: Dict[str, list] = {}
_FORGOT_LOCK = threading.Lock()


def _get_client_ip(request: Optional[Request]) -> str:
    if not request:
        return "local"
    fwd = request.headers.get("x-forwarded-for", "").split(",")[0].strip()
    if fwd:
        return fwd
    return request.client.host if request.client else "unknown"


def _create_captcha_challenge() -> Dict[str, Any]:
    """Menghasilkan kode CAPTCHA acak + gambar PNG noise terdistorsi (base64)."""
    from PIL import Image, ImageDraw, ImageFont

    code = "".join(secrets.choice(_CAPTCHA_CHARSET) for _ in range(5))
    cid = secrets.token_urlsafe(16)
    now = time.time()

    with _CAPTCHA_LOCK:
        expired = [k for k, v in _CAPTCHA_STORE.items() if now > v["expires_at"]]
        for k in expired:
            _CAPTCHA_STORE.pop(k, None)
        if len(_CAPTCHA_STORE) > 2000:
            _CAPTCHA_STORE.clear()
        _CAPTCHA_STORE[cid] = {"code": code, "expires_at": now + 300}

    width, height = 180, 56
    img = Image.new("RGB", (width, height), (241, 245, 249))
    draw = ImageDraw.Draw(img)

    # Garis pengganggu acak agar tidak mudah dibaca OCR sederhana
    for _ in range(7):
        x1, y1 = secrets.randbelow(width), secrets.randbelow(height)
        x2, y2 = secrets.randbelow(width), secrets.randbelow(height)
        col = (100 + secrets.randbelow(100), 116 + secrets.randbelow(90), 139 + secrets.randbelow(80))
        draw.line([(x1, y1), (x2, y2)], fill=col, width=1 + secrets.randbelow(2))

    # Titik noise
    for _ in range(140):
        px, py = secrets.randbelow(width), secrets.randbelow(height)
        col = (120 + secrets.randbelow(100), 130 + secrets.randbelow(100), 150 + secrets.randbelow(90))
        draw.point((px, py), fill=col)

    try:
        font = ImageFont.load_default(size=26)
    except TypeError:
        font = ImageFont.load_default()

    palette = [(15, 23, 42), (185, 28, 28), (21, 128, 61), (29, 78, 216), (126, 34, 206)]
    for idx, ch in enumerate(code):
        ch_img = Image.new("RGBA", (34, 42), (255, 255, 255, 0))
        ch_draw = ImageDraw.Draw(ch_img)
        ch_draw.text((4, 4), ch, font=font, fill=palette[idx % len(palette)])
        angle = secrets.randbelow(36) - 18
        rotated = ch_img.rotate(angle, expand=True, fillcolor=(255, 255, 255, 0))
        x_pos = 14 + idx * 31 + secrets.randbelow(4)
        y_pos = 6 + secrets.randbelow(10)
        img.paste(rotated, (x_pos, y_pos), rotated)

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    return {
        "captcha_id": cid,
        "image": f"data:image/png;base64,{b64}",
        "expires_in": 300,
    }


def _verify_and_consume_captcha(captcha_id: str, captcha_code: str) -> bool:
    """Memvalidasi CAPTCHA secara single-use (langsung hangus setelah 1x percobaan)."""
    cid = (captcha_id or "").strip()
    guess = (captcha_code or "").strip().upper()
    if not cid or not guess:
        return False
    with _CAPTCHA_LOCK:
        entry = _CAPTCHA_STORE.pop(cid, None)
    if not entry or time.time() > entry["expires_at"]:
        return False
    return secrets.compare_digest(entry["code"], guess)


def _check_login_rate_limit(client_ip: str, username: str) -> None:
    now = time.time()
    user_key = f"{client_ip}:{(username or '').strip().lower()}"
    ip_key = f"ip:{client_ip}"
    with _LOGIN_LOCK:
        for key in (user_key, ip_key):
            rec = _LOGIN_FAILURES.get(key)
            if rec and rec.get("locked_until", 0) > now:
                rem_mins = max(1, int((rec["locked_until"] - now + 59) // 60))
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail=f"Terlalu banyak percobaan gagal. Akses login dikunci sementara selama {rem_mins} menit."
                )


def _record_login_failure(client_ip: str, username: str, db: Optional[Session] = None) -> int:
    now = time.time()
    max_attempts = max(3, int(settings.LOGIN_MAX_ATTEMPTS))
    lock_secs = max(60, int(settings.LOGIN_LOCKOUT_MINUTES) * 60)
    user_key = f"{client_ip}:{(username or '').strip().lower()}"
    ip_key = f"ip:{client_ip}"
    attempts = 0
    locked_now = False

    with _LOGIN_LOCK:
        for key, limit in ((user_key, max_attempts), (ip_key, max_attempts * 3)):
            rec = _LOGIN_FAILURES.get(key)
            if not rec or (now - rec.get("first_at", now)) > lock_secs:
                rec = {"count": 0, "first_at": now, "locked_until": 0}
            rec["count"] += 1
            if rec["count"] >= limit:
                rec["locked_until"] = now + lock_secs
                if key == user_key:
                    locked_now = True
            _LOGIN_FAILURES[key] = rec
            if key == user_key:
                attempts = rec["count"]

    if db is not None:
        try:
            ActivityLogDAL(db).create_log(
                log_type="auth_failed",
                message=f"Percobaan login gagal untuk '{username}' dari IP {client_ip} ({attempts}/{max_attempts})."
                + (" Akun dikunci sementara!" if locked_now else ""),
                meta={"ip": client_ip, "username": username, "attempts": attempts, "locked": locked_now},
            )
        except Exception:
            pass
    return attempts


def _clear_login_failure(client_ip: str, username: str) -> None:
    user_key = f"{client_ip}:{(username or '').strip().lower()}"
    with _LOGIN_LOCK:
        _LOGIN_FAILURES.pop(user_key, None)


# Skema Request Body (Pydantic DTO)
class LoginRequest(BaseModel):
    username: str
    password: str
    captcha_id: str
    captcha_code: str

class RegisterRequest(BaseModel):
    username: str
    email: EmailStr
    password: str
    full_name: Optional[str] = None


@router.get("/captcha", summary="Buat Gambar CAPTCHA Login")
def get_captcha():
    """Menghasilkan CAPTCHA gambar acak sekali pakai untuk melindungi form login & reset password."""
    return _create_captcha_challenge()


@router.post("/login", summary="Login Pengguna & Dapatkan Token JWT")
def login(payload: LoginRequest, request: Request, db: Session = Depends(get_db)):
    """
    Endpoint Login yang dilindungi Brute-Force Lockout, CAPTCHA server-side,
    serta pelacakan sesi aktif AuthSession untuk batas waktu idle.
    """
    client_ip = _get_client_ip(request)
    _check_login_rate_limit(client_ip, payload.username)

    if not _verify_and_consume_captcha(payload.captcha_id, payload.captcha_code):
        _record_login_failure(client_ip, payload.username, db=db)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Kode CAPTCHA salah atau kedaluwarsa. Silakan masukkan kode yang baru."
        )

    auth_service = AuthService(db)
    user = auth_service.authenticate_user(payload.username, payload.password)
    if not user:
        attempts = _record_login_failure(client_ip, payload.username, db=db)
        max_att = max(3, int(settings.LOGIN_MAX_ATTEMPTS))
        rem = max(0, max_att - attempts)
        hint = f" (Sisa {rem} percobaan sebelum dikunci)" if rem > 0 else " (Akses dikunci sementara)"
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Username atau password salah!{hint}"
        )

    _clear_login_failure(client_ip, payload.username)
    token_data = auth_service.create_token_for_user(user, ip_address=client_ip)
    try:
        ActivityLogDAL(db).create_log(
            log_type="auth_login",
            message=f"User @{user.username} berhasil login dari IP {client_ip}.",
            user_id=user.id,
            meta={"ip": client_ip},
        )
    except Exception:
        pass
    return token_data


@router.post("/logout", summary="Keluar & Cabut Sesi JWT Aktif")
def logout(
    credentials=Depends(security_scheme),
    db: Session = Depends(get_db)
):
    """Mencabut AuthSession di server agar token tidak bisa dipakai lagi."""
    if credentials and credentials.credentials:
        payload = decode_access_token(credentials.credentials)
        if payload and payload.get("jti"):
            AuthService(db).revoke_session(payload.get("jti"))
    return {"success": True, "message": "Sesi berhasil diakhiri."}


@router.post("/register", summary="Registrasi Pengguna Baru")
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    """
    Endpoint Registrasi: Dinonaktifkan secara default demi keamanan (hanya Admin lewat RBAC).
    """
    if not settings.ALLOW_PUBLIC_REGISTER:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Registrasi publik dinonaktifkan demi keamanan. Hubungi Administrator untuk pembuatan akun."
        )
    rbac_service = RBACService(db)
    try:
        user = rbac_service.create_user(
            username=payload.username,
            email=payload.email,
            password=payload.password,
            full_name=payload.full_name
        )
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
    captcha_id: Optional[str] = None
    captcha_code: Optional[str] = None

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
    Dilengkapi rate limiting (maks 3x/15 menit) dan validasi CAPTCHA jika dikirim.
    """
    ident_key = (payload.identifier or "").strip().lower()
    now = time.time()
    with _FORGOT_LOCK:
        hist = [ts for ts in _FORGOT_RATE.get(ident_key, []) if (now - ts) < 900]
        if len(hist) >= 3:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Terlalu banyak permintaan reset password. Coba lagi dalam 15 menit."
            )
        hist.append(now)
        _FORGOT_RATE[ident_key] = hist

    if payload.captcha_id is not None:
        if not _verify_and_consume_captcha(payload.captcha_id, payload.captcha_code or ""):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Kode CAPTCHA tidak valid atau kedaluwarsa."
            )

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
    try:
        AuthService(db).revoke_all_user_sessions(user.id)
    except Exception:
        pass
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
    try:
        AuthService(db).revoke_all_user_sessions(current_user.id)
    except Exception:
        pass
    return {"message": "Password akun Anda berhasil diperbarui!"}

@router.get("/me", summary="Ambil Profil Pengguna Saat Ini")
def get_me(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    Endpoint Profil:
    Mengambil data user yang sedang login beserta daftar roles, hak akses, dan batas idle sesi.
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
        "permissions": permissions,
        "idle_timeout_minutes": settings.SESSION_IDLE_TIMEOUT_MINUTES,
    }
