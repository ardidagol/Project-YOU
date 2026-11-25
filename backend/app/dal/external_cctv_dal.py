"""
External CCTV Data Access Layer (ExternalCCTVDAL)
=================================================
Mengatur query database untuk konfigurasi CCTV eksternal (web-based).
"""

from typing import List, Optional
from sqlalchemy.orm import Session
from app.dal.base_dal import BaseDAL
from app.models.entities import ExternalCCTV


class ExternalCCTVDAL(BaseDAL[ExternalCCTV]):
    def __init__(self, db: Session):
        super().__init__(ExternalCCTV, db)

    def get_active(self) -> List[ExternalCCTV]:
        """Mengambil semua CCTV eksternal yang aktif."""
        return self.db.query(ExternalCCTV).filter(
            ExternalCCTV.is_active == True
        ).order_by(ExternalCCTV.created_at.desc()).all()

