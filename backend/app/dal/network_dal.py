"""
Network Data Access Layer (NetworkDAL)
======================================
Mengatur query database perangkat pemantau jaringan rumah (Router, PC, Smartphone, IoT).
"""

from typing import List, Optional
from datetime import datetime
from sqlalchemy.orm import Session
from app.dal.base_dal import BaseDAL
from app.models.entities import NetworkDevice

class NetworkDAL(BaseDAL[NetworkDevice]):
    def __init__(self, db: Session):
        super().__init__(NetworkDevice, db)

    def get_by_ip(self, ip_address: str) -> Optional[NetworkDevice]:
        """Mencari perangkat berdasarkan alamat IP."""
        return self.db.query(NetworkDevice).filter(NetworkDevice.ip_address == ip_address).first()

    def upsert_device(self, ip: str, mac: str, hostname: str, vendor: str, device_type: str, is_online: bool, latency: float) -> NetworkDevice:
        """
        Insert atau Update (Upsert) data perangkat hasil pemindaian jaringan.
        Jika IP sudah ada, update status dan latensinya.
        Jika belum ada, tambahkan perangkat baru.
        """
        device = self.get_by_ip(ip)
        if device:
            device.mac_address = mac or device.mac_address
            device.hostname = hostname or device.hostname
            device.vendor = vendor or device.vendor
            device.device_type = device_type or device.device_type
            device.is_online = is_online
            device.latency_ms = latency
            device.last_seen = datetime.utcnow()
            self.db.commit()
            self.db.refresh(device)
            return device
        else:
            new_dev = NetworkDevice(
                ip_address=ip,
                mac_address=mac,
                hostname=hostname,
                vendor=vendor,
                device_type=device_type,
                is_online=is_online,
                latency_ms=latency,
                last_seen=datetime.utcnow()
            )
            return self.create(new_dev)
