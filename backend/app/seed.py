"""
Database Seeder Module
======================
Mengisi database secara otomatis saat pertama kali aplikasi dijalankan.
Membuat Master Permissions, Roles (ADMIN, OPERATOR, VIEWER), Akun Pengguna Bawaan,
dan Perangkat Demo (CCTV & Network Devices).
"""

from sqlalchemy.orm import Session
from app.core.database import SessionLocal, Base, engine
from app.core.security import hash_password
from app.models.entities import User, Role, Permission, CCTVCamera, NetworkDevice, ExternalCCTV

# pyrefly: ignore[bad-function-definition]
def seed_database(db: Session = None):
    close_after = False
    if db is None:
        db = SessionLocal()
        close_after = True

    try:
        # Pastikan tabel-tabel sudah dibuat
        Base.metadata.create_all(bind=engine)

        # Migrasi kompatibilitas kolom jika tabel sudah ada dari versi sebelumnya
        with engine.connect() as conn:
            from sqlalchemy import text
            alter_queries = [
                "ALTER TABLE users ADD COLUMN IF NOT EXISTS display_name VARCHAR(100);",
                "ALTER TABLE users ADD COLUMN IF NOT EXISTS kode VARCHAR(50);",
                "ALTER TABLE users ADD COLUMN IF NOT EXISTS role VARCHAR(50) DEFAULT 'creator';",
                "ALTER TABLE users ADD COLUMN IF NOT EXISTS position VARCHAR(255);",
                "ALTER TABLE users ADD COLUMN IF NOT EXISTS avatar_text VARCHAR(50);",
                "ALTER TABLE users ADD COLUMN IF NOT EXISTS avatar_color VARCHAR(20) DEFAULT '#6366f1';",
                "ALTER TABLE users ADD COLUMN IF NOT EXISTS aktif BOOLEAN DEFAULT TRUE;"
            ]
            for query in alter_queries:
                try:
                    conn.execute(text(query))
                    conn.commit()
                except Exception:
                    pass

        # 1. Buat Daftar Permissions
        permissions_data = [
            # RBAC Module
            {"code": "rbac:view", "name": "Lihat Pengguna & Role", "module": "RBAC", "description": "Dapat melihat daftar user & role"},
            {"code": "rbac:manage", "name": "Kelola Pengguna & Role", "module": "RBAC", "description": "Dapat menambah/mengubah/menghapus user & role"},
            # Video & AI Clipper Module
            {"code": "video:view", "name": "Lihat Video", "module": "VIDEO", "description": "Dapat melihat daftar video & klip"},
            {"code": "video:upload", "name": "Unggah Video", "module": "VIDEO", "description": "Dapat mengunggah berkas video baru"},
            {"code": "video:edit", "name": "Edit Video & AI Clipper", "module": "VIDEO", "description": "Dapat memotong video & menjalankan AI Clipper"},
            # YouTube Module
            {"code": "youtube:view", "name": "Lihat Antrean YouTube", "module": "YOUTUBE", "description": "Dapat melihat status video di YouTube"},
            {"code": "youtube:upload", "name": "Unggah ke YouTube", "module": "YOUTUBE", "description": "Dapat menjadwalkan dan mempublish video ke YouTube"},
            # CCTV Module
            {"code": "cctv:view", "name": "Lihat Live CCTV", "module": "CCTV", "description": "Dapat memantau live stream CCTV"},
            {"code": "cctv:manage", "name": "Kontrol CCTV & Alarm", "module": "CCTV", "description": "Dapat mengubah setting rekaman & pemicu alarm"},
            # Network Module
            {"code": "network:view", "name": "Lihat Monitor Jaringan", "module": "NETWORK", "description": "Dapat melihat status perangkat jaringan"},
            {"code": "network:scan", "name": "Pindai Jaringan (Scan/Ping)", "module": "NETWORK", "description": "Dapat menjalankan ping sweep dan scanner jaringan"},
        ]

        perm_dict = {}
        for pdata in permissions_data:
            existing_perm = db.query(Permission).filter(Permission.code == pdata["code"]).first()
            if not existing_perm:
                new_perm = Permission(**pdata)
                db.add(new_perm)
                db.commit()
                db.refresh(new_perm)
                perm_dict[new_perm.code] = new_perm
            else:
                perm_dict[existing_perm.code] = existing_perm

        # 2. Buat Roles (ADMIN, OPERATOR, VIEWER)
        roles_config = [
            {
                "name": "ADMIN",
                "description": "Administrator Penuh (Memiliki seluruh akses sistem)",
                "perms": list(perm_dict.keys()) # Semua akses
            },
            {
                "name": "OPERATOR",
                "description": "Operator Studio (Video, YouTube, CCTV, Network)",
                "perms": [
                    "video:view", "video:upload", "video:edit",
                    "youtube:view", "youtube:upload",
                    "cctv:view", "cctv:manage",
                    "network:view", "network:scan"
                ]
            },
            {
                "name": "VIEWER",
                "description": "Penonton / Tamu (Hanya melihat status monitor)",
                "perms": [
                    "video:view", "youtube:view", "cctv:view", "network:view"
                ]
            }
        ]

        role_dict = {}
        for rdata in roles_config:
            existing_role = db.query(Role).filter(Role.name == rdata["name"]).first()
            if not existing_role:
                new_role = Role(name=rdata["name"], description=rdata["description"])
                for code in rdata["perms"]:
                    if code in perm_dict:
                        new_role.permissions.append(perm_dict[code])
                db.add(new_role)
                db.commit()
                db.refresh(new_role)
                role_dict[new_role.name] = new_role
            else:
                # Update permissions jika ada perubahan
                existing_role.permissions = [perm_dict[c] for c in rdata["perms"] if c in perm_dict]
                db.commit()
                role_dict[existing_role.name] = existing_role

        # 3. Buat Pengguna Default (admin, operator, viewer)
        default_users = [
            {"username": "admin", "email": "admin@projectyou.local", "name": "Master Administrator", "password": "admin123", "role": "ADMIN"},
            {"username": "operator", "email": "operator@projectyou.local", "name": "Studio Operator", "password": "operator123", "role": "OPERATOR"},
            {"username": "viewer", "email": "viewer@projectyou.local", "name": "Guest Viewer", "password": "viewer123", "role": "VIEWER"},
        ]

        for udata in default_users:
            existing_user = db.query(User).filter(User.username == udata["username"]).first()
            if not existing_user:
                new_user = User(
                    username=udata["username"],
                    email=udata["email"],
                    full_name=udata["name"],
                    hashed_password=hash_password(udata["password"]),
                    is_active=True
                )
                if udata["role"] in role_dict:
                    new_user.roles.append(role_dict[udata["role"]])
                db.add(new_user)
                db.commit()
                print(f"[SEED] Akun siap: {udata['username']} / {udata['password']} (Role: {udata['role']})")

        # 4. Buat Perangkat CCTV Demo jika belum ada
        if db.query(CCTVCamera).count() == 0:
            demo_cams = [
                CCTVCamera(name="Pintu Masuk Utama", location="Teras Depan", stream_url="rtsp://192.168.1.20:554/ch1", resolution="1080p FHD", fps=30, status="online", is_recording=True),
                CCTVCamera(name="Area Parkir & Mobil", location="Garasi", stream_url="rtsp://192.168.1.21:554/ch1", resolution="1080p FHD", fps=30, status="online", is_recording=True),
                CCTVCamera(name="Ruang Tamu & Studio", location="Lantai 1", stream_url="rtsp://192.168.1.22:554/ch1", resolution="1080p FHD", fps=30, status="online", is_recording=True),
                CCTVCamera(name="Taman & Gazebo", location="Halaman Belakang", stream_url="rtsp://192.168.1.23:554/ch1", resolution="1080p FHD", fps=25, status="online", is_recording=False),
            ]
            db.add_all(demo_cams)
            db.commit()
            print("[SEED] 4 Kamera CCTV Default berhasil dibuat.")

        # 4b. Buat CCTV Eksternal Default (pantau.himatech.my.id)
        if db.query(ExternalCCTV).count() == 0:
            ext_cctv = ExternalCCTV(
                name="Pantau Himatech",
                site_url="https://pantau.himatech.my.id",
                username="",
                password="",
                notes="CCTV monitoring dari pantau.himatech.my.id — isi username & password di form setting.",
                is_active=True
            )
            db.add(ext_cctv)
            db.commit()
            print("[SEED] CCTV Eksternal (pantau.himatech.my.id) berhasil didaftarkan.")

        # 5. Buat Perangkat Jaringan Demo jika belum ada
        if db.query(NetworkDevice).count() == 0:
            demo_devices = [
                NetworkDevice(ip_address="192.168.1.1", mac_address="6C:11:BA:32:18:92", hostname="Main Gateway Router", vendor="Indihome / Fiberhome", device_type="router", is_online=True, latency_ms=8.0),
                NetworkDevice(ip_address="192.168.1.5", mac_address="-", hostname="Studio Master Workstation (Host)", vendor="Windows PC Host", device_type="pc", is_online=True, latency_ms=5.0),
                NetworkDevice(ip_address="192.168.1.4", mac_address="AE:A9:39:1B:66:A0", hostname="Studio Wireless Client", vendor="Mobile Device", device_type="phone", is_online=True, latency_ms=15.0),
                NetworkDevice(ip_address="8.8.8.8", mac_address="-", hostname="Google DNS (Internet Check)", vendor="Google Cloud", device_type="other", is_online=True, latency_ms=21.0),
            ]
            db.add_all(demo_devices)
            db.commit()
            print("[SEED] Data perangkat jaringan default berhasil disiapkan.")

        # 6. Seed Default YouTube Settings
        from app.services.youtube_service import YouTubeService
        yt_service = YouTubeService(db)
        yt_service.ensure_default_settings()
        print("[SEED] Konfigurasi YouTube Studio default berhasil disiapkan.")

        # 7. Seed Teras Studio Users (Kompatibilitas Penuh)
        from app.models.entities import SmartDevice, Scene, Schedule, ActivityLog
        teras_users = [
            {"username": "studio_master", "display_name": "Ardianto (Teras Master)", "role": "super_admin", "avatar_color": "#8b5cf6", "kode": "ADM", "email": "admin@teras.studio", "password": "admin", "position": "Owner & Studio Master", "avatar_text": "ADM"},
            {"username": "kreator", "display_name": "Studio Video Creator", "role": "creator", "avatar_color": "#f59e0b", "kode": "CREATOR", "email": "creator@teras.studio", "password": "teras123", "position": "Content Creator & Editor", "avatar_text": "CRT"},
            {"username": "keluarga", "display_name": "Keluarga Teras", "role": "family", "avatar_color": "#10b981", "kode": "HOME", "email": "keluarga@teras.studio", "password": "teras123", "position": "Anggota Keluarga", "avatar_text": "HOM"},
            {"username": "tamu", "display_name": "Tamu / Pengunjung", "role": "viewer", "avatar_color": "#6b7280", "kode": "GUEST", "email": "tamu@teras.studio", "password": "admin", "position": "Guest Monitor", "avatar_text": "GST"}
        ]
        for tu in teras_users:
            eu = db.query(User).filter(User.username == tu["username"]).first()
            if not eu:
                u_obj = User(
                    username=tu["username"],
                    display_name=tu["display_name"],
                    full_name=tu["display_name"],
                    email=tu["email"],
                    hashed_password=hash_password(tu["password"]),
                    role=tu["role"],
                    avatar_color=tu["avatar_color"],
                    avatar_text=tu["avatar_text"],
                    kode=tu["kode"],
                    position=tu["position"],
                    aktif=True,
                    is_active=True
                )
                if tu["role"] in ["super_admin", "admin"] and "ADMIN" in role_dict:
                    u_obj.roles.append(role_dict["ADMIN"])
                elif "OPERATOR" in role_dict:
                    u_obj.roles.append(role_dict["OPERATOR"])
                db.add(u_obj)
                db.commit()
                print(f"[SEED] Akun Teras Studio siap: {tu['username']} / {tu['password']}")

        # 8. Seed Smart Devices
        if db.query(SmartDevice).count() == 0:
            devices_data = [
                SmartDevice(id="dev_light_front", name="Lampu Teras Depan", room="Teras & Pagar", type="light", state=True, brightness=85, color="#fff3cd", temperature=0.0, icon="Lightbulb"),
                SmartDevice(id="dev_light_living", name="Lampu Ruang Keluarga", room="Ruang Keluarga", type="light", state=True, brightness=100, color="#ffffff", temperature=0.0, icon="Lightbulb"),
                SmartDevice(id="dev_light_bedroom", name="Lampu Kamar Utama", room="Kamar Tidur", type="light", state=False, brightness=60, color="#ffe4b5", temperature=0.0, icon="Lightbulb"),
                SmartDevice(id="dev_ac_living", name="AC Ruang Keluarga", room="Ruang Keluarga", type="ac", state=True, brightness=100, color="#cce5ff", temperature=26.0, icon="Wind"),
                SmartDevice(id="dev_fan_bedroom", name="Kipas Kamar", room="Kamar Tidur", type="fan", state=True, brightness=60, color="#f0f0f0", temperature=0.0, icon="Wind"),
                SmartDevice(id="dev_tv_living", name="Smart TV", room="Ruang Keluarga", type="tv", state=False, brightness=100, color="#1a1a2e", temperature=0.0, icon="Tv"),
                SmartDevice(id="dev_camera_front", name="CCTV Depan", room="Teras & Pagar", type="camera", state=True, brightness=100, color="#f3f4f6", temperature=0.0, icon="Camera"),
                SmartDevice(id="dev_gate", name="Pintu Pagar", room="Teras & Pagar", type="gate", state=False, brightness=100, color="#f3f4f6", temperature=0.0, icon="DoorOpen"),
            ]
            db.add_all(devices_data)
            db.commit()
            print("[SEED] 8 Perangkat Smart Home berhasil dibuat.")

        # 9. Seed Scenes
        if db.query(Scene).count() == 0:
            scenes_data = [
                Scene(
                    id="scene_good_morning",
                    name="Selamat Pagi",
                    icon="Sun",
                    color="#f59e0b",
                    description="Aktifkan lampu dan AC pagi hari",
                    device_actions=[
                        {"deviceId": "dev_light_front", "state": True, "brightness": 100},
                        {"deviceId": "dev_light_living", "state": True, "brightness": 100},
                        {"deviceId": "dev_ac_living", "state": True}
                    ]
                ),
                Scene(
                    id="scene_movie_mode",
                    name="Mode Nonton",
                    icon="Tv",
                    color="#6366f1",
                    description="Mode nonton TV di ruang keluarga",
                    device_actions=[
                        {"deviceId": "dev_tv_living", "state": True},
                        {"deviceId": "dev_light_living", "state": True, "brightness": 30},
                        {"deviceId": "dev_ac_living", "state": True}
                    ]
                ),
                Scene(
                    id="scene_sleep_mode",
                    name="Mode Tidur",
                    icon="Moon",
                    color="#8b5cf6",
                    description="Matikan semua kecuali kamar",
                    device_actions=[
                        {"deviceId": "dev_light_front", "state": False},
                        {"deviceId": "dev_light_living", "state": False},
                        {"deviceId": "dev_light_bedroom", "state": True, "brightness": 20},
                        {"deviceId": "dev_fan_bedroom", "state": True}
                    ]
                ),
                Scene(
                    id="scene_away_mode",
                    name="Mode Pergi",
                    icon="LogOut",
                    color="#ef4444",
                    description="Matikan semua perangkat, aktifkan CCTV",
                    device_actions=[
                        {"deviceId": "dev_light_front", "state": False},
                        {"deviceId": "dev_light_living", "state": False},
                        {"deviceId": "dev_ac_living", "state": False},
                        {"deviceId": "dev_tv_living", "state": False},
                        {"deviceId": "dev_camera_front", "state": True}
                    ]
                ),
                Scene(
                    id="scene_studio_mode",
                    name="Mode Studio",
                    icon="Video",
                    color="#10b981",
                    description="Setup pencahayaan untuk rekam video",
                    device_actions=[
                        {"deviceId": "dev_light_front", "state": True, "brightness": 90},
                        {"deviceId": "dev_light_living", "state": True, "brightness": 100},
                        {"deviceId": "dev_ac_living", "state": True},
                        {"deviceId": "dev_fan_bedroom", "state": False}
                    ]
                )
            ]
            db.add_all(scenes_data)
            db.commit()
            print("[SEED] 5 Scene Preset Suasana berhasil dibuat.")

        # 10. Seed Schedules & Activity Log
        if db.query(Schedule).count() == 0:
            schedules_data = [
                Schedule(title="Otomasi Lampu Senja", type="home", description="Nyalakan lampu teras dan ruang keluarga setiap senja", cron="0 18 * * *", recurrence="daily", days=["1","2","3","4","5","6","7"], action_type="scene", action_payload={"sceneId": "scene_good_morning"}, enabled=True),
                Schedule(title="Matikan Lampu Subuh", type="home", description="Matikan semua lampu teras otomatis saat fajar", cron="0 5 * * *", recurrence="daily", days=["1","2","3","4","5","6","7"], action_type="scene", action_payload={"sceneId": "scene_sleep_mode"}, enabled=True)
            ]
            db.add_all(schedules_data)
            db.commit()
            print("[SEED] 2 Jadwal Otomasi Bawaan berhasil dibuat.")

        if db.query(ActivityLog).count() == 0:
            initial_log = ActivityLog(
                type="system",
                message="Sistem Project YOU berhasil diinisialisasi secara terpadu",
                meta={"source": "DatabaseSeeder", "status": "success"}
            )
            db.add(initial_log)
            db.commit()

        print("[SEED] Sukses! Database telah diinisialisasi sepenuhnya.")
    finally:
        if close_after:
            db.close()

if __name__ == "__main__":
    seed_database()
