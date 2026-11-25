"""
User Data Access Layer (UserDAL)
================================
Mengatur operasi database khusus untuk User dan relasi Role.
Mewarisi (Inheritance) BaseDAL.
"""

from typing import Optional, List
from sqlalchemy.orm import Session
from app.dal.base_dal import BaseDAL
from app.models.entities import User, Role

class UserDAL(BaseDAL[User]):
    def __init__(self, db: Session):
        super().__init__(User, db)

    def get_by_username(self, username: str) -> Optional[User]:
        """Mencari user berdasarkan username yang unik."""
        return self.db.query(User).filter(User.username == username).first()

    def get_by_email(self, email: str) -> Optional[User]:
        """Mencari user berdasarkan alamat email."""
        return self.db.query(User).filter(User.email == email).first()

    def assign_role(self, user: User, role: Role) -> User:
        """Menambahkan role ke user jika belum ada."""
        if role not in user.roles:
            user.roles.append(role)
            self.db.commit()
            self.db.refresh(user)
        return user

    def set_roles(self, user: User, roles: List[Role]) -> User:
        """Mengganti seluruh daftar role milik user."""
        user.roles = roles
        self.db.commit()
        self.db.refresh(user)
        return user
