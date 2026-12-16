# 🎬 Project YOU
> **Aplikasi Web Terpadu: RBAC Lengkap, Video Editor & AI Clipper, YouTube Publisher, Smart Home Studio, dan Otomasi Jadwal.**

Dibangun menggunakan **Python FastAPI (Arsitektur OOP: Controller, Service, DAL/Repository)** untuk Backend dan **Nuxt 3 (Style Theme Component System)** untuk Frontend, serta **PostgreSQL** dan **Docker Compose**.

---

## 🏛️ 1. Arsitektur Pemrograman (Layered OOP Architecture)

Arsitektur aplikasi ini disusun sangat rapi dan berjenjang dengan komentar penjelasan di setiap baris kodenya:

```
├── backend/
│   ├── app/
│   │   ├── controllers/      👉 Lapisan 1: HTTP Request, Validasi Data, dan Penjaga Izin RBAC
│   │   │   ├── auth_controller.py      (Login, Register, Profil Me)
│   │   │   ├── rbac_controller.py      (CRUD Pengguna, Role, Hak Akses)
│   │   │   ├── video_controller.py     (Upload Video, Manual Trim, AI Clipper)
│   │   │   ├── youtube_controller.py   (Antrean Upload & Publish ke YouTube)
│   │   │   ├── home_controller.py      (Kontrol Smart Device & Scene Suasana)
│   │   │   └── clip_job_controller.py  (Manajemen Job AI Clipper)
│   │   │
│   │   ├── services/         👉 Lapisan 2: Logika Bisnis & Komputasi
│   │   │   ├── auth_service.py         (Verifikasi Password, Pembuatan Token JWT)
│   │   │   ├── rbac_service.py         (Aturan Role-Based Access Control)
│   │   │   ├── video_service.py        (FFmpeg Trimming & Algoritma AI Clipper Hook/Virality)
│   │   │   ├── youtube_service.py      (Simulasi / Integrasi YouTube Publishing)
│   │   │   └── home_control_service.py (Kontrol Perangkat Rumah & Saklar Cepat)
│   │   │
│   │   ├── dal/              👉 Lapisan 3: DAL (Data Access Layer) / Repository Pattern
│   │   │   ├── base_dal.py             (Generic CRUD: get, create, update, delete)
│   │   │   ├── user_dal.py             (Query Khusus Tabel User & Roles)
│   │   │   ├── role_dal.py             (Query Khusus Tabel Role & Permissions)
│   │   │   ├── video_dal.py            (Query Khusus Video & Video Clips)
│   │   │   ├── youtube_dal.py          (Query Antrean YouTube)
│   │   │   └── device_dal.py           (Query Smart Device & Scenes)
│   │   │
│   │   ├── models/           👉 Lapisan Database Entities (SQLAlchemy ORM)
│   │   │   └── entities.py             (Definisi Tabel Database PostgreSQL)
│   │   ├── core/             👉 Keamanan, Koneksi DB & Dependency Injection
│   │   └── seed.py           👉 Pengisi data awal otomatis (Roles, Admin, Smart Devices, Scenes)
│   ├── main.py               👉 Titik masuk utama server backend
│   └── Dockerfile            👉 Kontainerisasi Python + FFmpeg
│
├── frontend/
│   ├── assets/css/style.css  👉 Style Theme System (Hijau Zamrud Modern, Dark/Light Mode)
│   ├── components/           👉 Komponen UI (Sidebar, Topbar dengan status profil)
│   ├── composables/          👉 useAuth (Status RBAC) & useApi (Pemanggil API otomatis)
│   ├── pages/                👉 Halaman Aplikasi
│   │   ├── login.vue                   (Halaman Login + Tombol Akun Demo)
│   │   ├── index.vue                   (Dashboard Ringkasan Sistem & Kontrol Cepat)
│   │   ├── rbac.vue                    (Manajemen Pengguna & Matriks Hak Akses)
│   │   ├── home-control.vue            (Kontrol Smart Home & Preset Suasana)
│   │   ├── video-cutter.vue            (Pemotong Video Cepat di Browser)
│   │   ├── video-editor.vue            (Player Video, Scrubber, Manual Trim & AI Clipper)
│   │   ├── youtube.vue                 (Antrean & Publikasi Video YouTube)
│   │   └── scheduler.vue               (Jadwal Rutinitas & Smart Otomasi)
│   └── Dockerfile            👉 Kontainerisasi Nuxt 3
│
├── docker/
│   └── init.sql              👉 Skema DDL awal Database PostgreSQL
├── docker-compose.yml        👉 Orkestrasi 3 Kontainer (Postgres, Backend, Frontend)
└── run.bat                   👉 File eksekusi cepat untuk pengguna Windows
```

---

## 🔑 2. Akun Demo Bawaan (Default Credentials)

Saat pertama kali dijalankan, sistem otomatis membuat akun pengguna dengan tingkatan hak akses:

| Role | Username | Password | Deskripsi Akses |
|---|---|---|---|
| **ADMIN** | `admin` | `admin123` | **Akses Penuh:** Kelola RBAC, Video, YouTube, & Smart Devices |
| **OPERATOR** | `operator` | `operator123` | **Akses Operasional:** Video Editor, AI Clipper, YouTube Studio |
| **VIEWER** | `viewer` | `viewer123` | **Akses Baca:** Hanya memantau dashboard & melihat status |

*(Di halaman login juga telah disediakan tombol klik 1-detik untuk mengisi otomatis kredensial di atas)*.

---

## 🚀 3. Cara Menjalankan Aplikasi

### Opsi A: Menggunakan Docker Compose (Sangat Direkomendasikan)
Cukup jalankan file `run.bat` di Windows atau ketik perintah:
```bash
docker compose up --build
```
Setelah berjalan:
- **Frontend Nuxt Web**: Buka di browser `http://localhost:3100`
- **Backend API & Swagger Docs**: Buka di browser `http://localhost:8100/docs`
- **Database PostgreSQL**: Port `5435` (Username: `postgres`, Password: `postgres123`, DB: `projectyou_db`)

### Opsi B: Menjalankan Secara Lokal (Tanpa Docker)
1. **Jalankan Backend Python**:
   ```bash
   cd backend
   py -m pip install -r requirements.txt
   py main.py
   ```
2. **Jalankan Frontend Nuxt**:
   ```bash
   cd frontend
   npm install
   npm run dev
   ```

---

## ✨ 4. Fitur-Fitur Utama

1. **RBAC (Role-Based Access Control) Lengkap**:
   - Manajemen Pengguna (Tambah, Edit Role, Aktif/Nonaktifkan akun, Hapus).
   - Matriks Hak Akses (Role Permissions Matrix) interaktif dengan checkbox.
   - Guard RBAC berbasis decorator di Python (`require_permission`) dan visibility directive di Nuxt.

2. **Video Editor & AI Clipper**:
   - Pemutar video dengan kontrol scrub & waktu realtime.
   - Pemotong Manual (Trim) menentukan detik mulai dan detik akhir.
   - **AI Auto-Clipper**: Menganalisis video dan otomatis memotong cuplikan terbaik (Hook Viral, Solusi Utama, Call to Action).

3. **YouTube Publisher & Scheduler**:
   - Form metadata YouTube lengkap (Judul, Deskripsi, Tags, Kategori, Privasi: Public / Unlisted / Private).
   - Antrean proses upload dengan indikator persentase progress.

4. **Kontrol Rumah & Preset Suasana (Scenes)**:
   - Manajemen saklar lampu, AC, smart appliances, dan preset suasana (Selamat Pagi, Mode Nonton, Mode Studio).

5. **Smart Scheduler & Rutinitas**:
   - Penjadwalan rutinitas otomatis berdasarkan cron harian/mingguan.

6. **Desain CSS Emerald Theme**:
   - Tema hijau zamrud modern (*Emerald & Teal*), responsif, dan mendukung **Dark Mode / Light Mode** dengan sekali klik.
