"""
Security Core Module
====================
Mengatur pembuatan token JWT (JSON Web Token), verifikasi token,
dan enkripsi hash password untuk sistem Autentikasi & RBAC.
"""

from datetime import datetime, timedelta, timezone
from typing import Optional, Dict, Any
from jose import jwt, JWTError
import hashlib
from app.config import settings

def hash_password(plain_password: str) -> str:
    """
    Enkripsi password menggunakan SHA-256 + Salt rahasia.
    Metode ini sangat stabil, cepat, tanpa dependensi kompilator C di Windows.
    """
    salted = f"{settings.SECRET_KEY}:{plain_password}"
    return hashlib.sha256(salted.encode('utf-8')).hexdigest()

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Memvalidasi apakah password plaintext sesuai dengan hash di database."""
    return hash_password(plain_password) == hashed_password

def create_access_token(data: Dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
    """
    Membuat JWT Access Token yang berisi payload user (id, username, roles, permissions).
    Token ini akan disimpan di browser (cookie atau localStorage).
    """
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt

def decode_access_token(token: str) -> Optional[Dict[str, Any]]:
    """Membongkar dan memvalidasi JWT token."""
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        return payload
    except JWTError:
        return None
