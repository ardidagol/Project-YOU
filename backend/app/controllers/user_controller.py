"""
Teras Studio Compatible Users Controller
========================================
Menyediakan endpoint `/api/users` yang kompatibel dengan antarmuka Teras Studio
maupun sistem autentikasi Project YOU.
"""

from typing import List, Optional, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import func
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.entities import User
from app.core.security import hash_password

router = APIRouter(prefix="/users", tags=["Users Studio"])

class CreateOrUpdateUserRequest(BaseModel):
    name: Optional[str] = None
    display_name: Optional[str] = None
    username: Optional[str] = None
    kode: Optional[str] = None
    role: Optional[str] = "creator"
    email: Optional[str] = None
    password: Optional[str] = "teras123"
    position: Optional[str] = "Studio Member"
    avatarText: Optional[str] = None
    avatar_text: Optional[str] = None
    avatarColor: Optional[str] = "#6366f1"
    avatar_color: Optional[str] = "#6366f1"
    aktif: Optional[bool] = True

@router.get("", summary="Daftar Pengguna Studio")
def get_studio_users(db: Session = Depends(get_db)):
    users = db.query(User).order_by(User.id.asc()).all()
    results = []
    for u in users:
        d_name = u.display_name or u.full_name or u.username
        kd = u.kode or (u.username[:3].upper() if u.username else "USR")
        av_txt = u.avatar_text or kd[:3]
        results.append({
            "id": u.id,
            "username": u.username,
            "display_name": d_name,
            "name": d_name,
            "full_name": u.full_name or d_name,
            "role": u.role or (u.roles[0].name.lower() if u.roles else "viewer"),
            "kode": kd,
            "email": u.email,
            "position": u.position or "Studio Member",
            "avatar_color": u.avatar_color or "#6366f1",
            "avatarColor": u.avatar_color or "#6366f1",
            "avatar_text": av_txt,
            "avatarText": av_txt,
            "aktif": u.aktif if u.aktif is not None else u.is_active,
            "is_active": u.is_active,
            "created_at": u.created_at.isoformat() if u.created_at else None
        })
    return results

@router.post("", summary="Tambah Pengguna Studio")
def create_studio_user(payload: CreateOrUpdateUserRequest, db: Session = Depends(get_db)):
    name = (payload.name or payload.display_name or "").strip()
    kode = (payload.kode or payload.username or (name[:3] if name else "USR")).upper().strip()
    username = (payload.username or kode.lower() or name.lower().replace(" ", "_")).strip()

    if not name:
        raise HTTPException(status_code=400, detail="Nama pengguna wajib diisi")

    email = payload.email or f"{kode.lower()}@teras.studio"
    av_txt = payload.avatarText or payload.avatar_text or kode[:3]
    av_col = payload.avatarColor or payload.avatar_color or "#6366f1"
    raw_pass = payload.password or "teras123"

    user = db.query(User).filter(
        (func.lower(User.username) == username.strip().lower()) | 
        (func.lower(User.email) == email.strip().lower())
    ).first()
    if not user:
        user = User(
            username=username,
            email=email,
            full_name=name,
            display_name=name,
            hashed_password=hash_password(raw_pass),
            kode=kode,
            role=payload.role or "creator",
            position=payload.position or "Studio Member",
            avatar_text=av_txt,
            avatar_color=av_col,
            aktif=payload.aktif if payload.aktif is not None else True,
            is_active=True
        )
        db.add(user)
    else:
        user.display_name = name
        user.full_name = name
        user.role = payload.role or user.role
        user.email = email
        user.position = payload.position or user.position
        user.avatar_color = av_col
        user.avatar_text = av_txt
        user.aktif = payload.aktif if payload.aktif is not None else True
        if payload.password:
            user.hashed_password = hash_password(payload.password)

    db.commit()
    db.refresh(user)

    return {
        "id": user.id,
        "username": user.username,
        "name": user.display_name,
        "kode": user.kode,
        "email": user.email,
        "role": user.role,
        "avatarText": user.avatar_text,
        "avatarColor": user.avatar_color,
        "position": user.position,
        "aktif": user.aktif
    }

@router.put("/{param}", summary="Perbarui Data Pengguna Studio")
def update_studio_user(param: str, payload: Dict[str, Any], db: Session = Depends(get_db)):
    if param.isdigit():
        user = db.query(User).filter(User.id == int(param)).first()
    else:
        user = db.query(User).filter(
            (func.lower(User.username) == param.strip().lower()) | 
            (User.kode == param.upper())
        ).first()

    if not user:
        raise HTTPException(status_code=404, detail="Pengguna tidak ditemukan")

    if "name" in payload or "display_name" in payload:
        name = payload.get("name") or payload.get("display_name")
        user.display_name = name
        user.full_name = name
    if "role" in payload:
        user.role = payload["role"]
    if "email" in payload:
        user.email = payload["email"]
    if "position" in payload:
        user.position = payload["position"]
    if "avatar_color" in payload or "avatarColor" in payload:
        user.avatar_color = payload.get("avatar_color") or payload.get("avatarColor")
    if "avatar_text" in payload or "avatarText" in payload:
        user.avatar_text = payload.get("avatar_text") or payload.get("avatarText")
    if "aktif" in payload:
        user.aktif = bool(payload["aktif"])
        user.is_active = bool(payload["aktif"])
    if "password" in payload and payload["password"]:
        user.hashed_password = hash_password(payload["password"])

    db.commit()
    db.refresh(user)
    return {"success": True, "id": user.id}

@router.delete("/{param}", summary="Hapus Pengguna Studio")
def delete_studio_user(param: str, db: Session = Depends(get_db)):
    if param.isdigit():
        user = db.query(User).filter(User.id == int(param)).first()
    else:
        user = db.query(User).filter(
            (func.lower(User.username) == param.strip().lower()) | 
            (User.kode == param.upper())
        ).first()

    if not user:
        raise HTTPException(status_code=404, detail="Pengguna tidak ditemukan")

    db.delete(user)
    db.commit()
    return {"success": True}
