"""
Base Data Access Layer (BaseDAL)
================================
Prinsip OOP (Object-Oriented Programming):
DAL adalah lapisan khusus yang bertugas melakukan interaksi langsung dengan database (Query, Insert, Update, Delete).
Dengan adanya BaseDAL, kita tidak perlu menulis ulang query dasar (CRUD) untuk setiap tabel.
Semua DAL spesifik (UserDAL, VideoDAL, dll) akan mewarisi (inherit) fungsi-fungsi dari BaseDAL ini.
"""

from typing import Generic, TypeVar, Type, List, Optional
from sqlalchemy.orm import Session

# Generic Type untuk Entity Model Database
T = TypeVar("T")

class BaseDAL(Generic[T]):
    """
    Parent Class untuk seluruh Data Access Layer.
    Menerapkan pola Repository Pattern dalam OOP.
    """
    def __init__(self, model: Type[T], db: Session):
        self.model = model
        self.db = db

    def get_by_id(self, item_id: int) -> Optional[T]:
        """Mencari satu data berdasarkan Primary Key ID."""
        # pyrefly: ignore[missing-attribute]
        return self.db.query(self.model).filter(self.model.id == item_id).first()

    def get_all(self, skip: int = 0, limit: int = 100) -> List[T]:
        """Mengambil daftar seluruh data dengan fitur pagination."""
        return self.db.query(self.model).offset(skip).limit(limit).all()

    def create(self, item: T) -> T:
        """Menyimpan objek data baru ke dalam database."""
        self.db.add(item)
        self.db.commit()
        self.db.refresh(item)
        return item

    def update(self, item: T) -> T:
        """Menyimpan perubahan objek data ke dalam database."""
        self.db.commit()
        self.db.refresh(item)
        return item

    def delete(self, item_id: int) -> bool:
        """Menghapus data dari database berdasarkan ID."""
        obj = self.get_by_id(item_id)
        if obj:
            self.db.delete(obj)
            self.db.commit()
            return True
        return False
