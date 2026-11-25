# 🎥 Project YOU
> **Aplikasi Web Terpadu: RBAC Lengkap, Video Editor & AI Clipper, YouTube Publisher, CCTV Surveillance, dan Home Network Monitor.**

Dibangun menggunakan **Python FastAPI (Arsitektur OOP: Controller, Service, DAL/Repository)** untuk Backend dan **Nuxt 3 (Style Theme Component System)** untuk Frontend, serta **PostgreSQL** dan **Docker Compose**.

---

## 🏗️ 1. Arsitektur Pemrograman (Mudah Dipelajari untuk Pemula)

Bagi Anda yang baru pertama kali menggunakan Python dan Nuxt, arsitektur aplikasi ini sengaja disusun sangat rapi dan berjenjang (Layered OOP Architecture) dengan komentar penjelasan di setiap baris kodenya:

```
├── backend/
│   ├── app/
│   │   ├── controllers/      👉 Lapisan 1: Menerima HTTP Request, Validasi Data, dan Penjaga Izin RBAC
│   │   │   ├── auth_controller.py      (Login, Register, Profil Me)
│   │   │   ├── rbac_controller.py      (CRUD Pengguna, Role, Hak Akses)
│   │   │   ├── video_controller.py     (Upload Video, Manual Trim, AI Clipper)
│   │   │   ├── youtube_controller.py   (Antrean Upload & Publish ke YouTube)
│   │   │   ├── cctv_controller.py      (Live Stream MJPEG, Snapshot, Alarm)
│   │   │   └── network_controller.py   (Ping Host, LAN Device Scanner)
│   │   │
│   │   ├── services/         👉 Lapisan 2: Logika Bisnis & Komputasi
│   │   │   ├── auth_service.py         (Verifikasi Password, Pembuatan Token JWT)
│   │   │   ├── rbac_service.py         (Aturan Role-Based Access Control)
│   │   │   ├── video_service.py        (FFmpeg Trimming & Algoritma AI Clipper Hook/Virality)
│   │   │   ├── youtube_service.py      (Simulasi / Integrasi YouTube Publishing)
│   │   │   ├── cctv_service.py         (MJPEG Stream Generator, Motion Detector)
│   │   │   └── network_service.py      (Ping Engine OS & Subnet ARP/Sweep)
│   │   │
│   │   ├── dal/              👉 Lapisan 3: DAL (Data Access Layer) / Repository Pattern
│   │   │   ├── base_dal.py             (Generic CRUD: get, create, update, delete)
│   │   │   ├── user_dal.py             (Query Khusus Tabel User & Roles)
│   │   │   ├── role_dal.py             (Query Khusus Tabel Role & Permissions)
│   │   │   ├── video_dal.py            (Query Khusus Video & Video Clips)
│   │   │   ├── youtube_dal.py          (Query Antrean YouTube)
│   │   │   ├── cctv_dal.py             (Query Kamera & Log Alarm Kejadian)
│   │   │   └── network_dal.py          (Query Perangkat Jaringan Rumah)
│   │   │
│   │   ├── models/           👉 Lapisan Database Entities (SQLAlchemy ORM)
│   │   │   └── entities.py             (Definisi Tabel Database PostgreSQL)
│   │   ├── core/             👉 Keamanan, Koneksi DB & Dependency Injection
│   │   └── seed.py           👉 Pengisi data awal otomatis (Roles, Admin, CCTV, Network)
│   ├── main.py               👉 Titik masuk utama server backend
│   └── Dockerfile            👉 Kontainerisasi Python + FFmpeg
│
├── frontend/
│   ├── assets/css/style.css  👉 Style Theme System (Hijau Zamrud Modern, Dark/Light Mode)
│   ├── components/           👉 Komponen UI (Sidebar, Topbar dengan status profil)
│   ├── composables/          👉 useAuth (Status RBAC) & useApi (Pemanggil API otomatis)
│   ├── pages/                👉 Halaman Aplikasi
│   │   ├── login.vue                   (Halaman Login + Tombol Akun Demo)
│   │   ├── index.vue                   (Dashboard Ringkasan Sistem)
│   │   ├── rbac.vue                    (Manajemen Pengguna & Matriks Hak Akses)
│   │   ├── video-editor.vue            (Player Video, Scrubber, Manual Trim & AI Clipper)
│   │   ├── youtube.vue                 (Antrean & Publikasi Video YouTube)
│   │   ├── cctv.vue                    (Monitor CCTV Multi-Cam Grid 2x2, Snapshot, Alarm)
│   │   └── network.vue                 (Monitor Jaringan, Ping Test & Scanner Perangkat)
│   └── Dockerfile            👉 Kontainerisasi Nuxt 3
│
├── docker/
│   └── init.sql              👉 Skema DDL awal Database PostgreSQL
├── docker-compose.yml        👉 Orkestrasi 3 Kontainer (Postgres, Backend, Frontend)
└── run.bat                   👉 File eksekusi cepat untuk pengguna Windows
```

---

## 🔑 2. Akun Demo Bawaan (Default Credentials)

Saat pertama kali dijalankan, sistem otomatis membuat 3 akun pengguna dengan tingkatan hak akses berbeda:

| Role | Username | Password | Deskripsi Akses |
|---|---|---|---|
| **ADMIN** | `admin` | `admin123` | **Akses Penuh:** Kelola RBAC, Video, YouTube, CCTV, & Jaringan |
| **OPERATOR** | `operator` | `operator123` | **Akses Operasional:** Video, AI Clipper, YouTube, CCTV, & Jaringan |
| **VIEWER** | `viewer` | `viewer123` | **Akses Baca:** Hanya memantau dashboard & melihat monitor |

*(Di halaman login juga telah disediakan tombol klik 1-detik untuk mengisi otomatis kredensial di atas)*.

---

## 🚀 3. Cara Menjalankan Aplikasi

### Opsi A: Menggunakan Docker Compose (Sangat Direkomendasikan)
Cukup jalankan file `run.bat` di Windows atau ketik perintah:
```bash
docker compose up --build
```
Setelah berjalan:
- **Frontend Nuxt Web**: Buka di browser `http://localhost:3000`
- **Backend API & Swagger Docs**: Buka di browser `http://localhost:8000/docs`
- **Database PostgreSQL**: Port `5432` (Username: `postgres`, Password: `postgres123`, DB: `homestudio_db`)

### Opsi B: Menjalankan Secara Lokal (Tanpa Docker)
Jika Anda ingin belajar dan mengubah kode langsung di mesin lokal:
1. **Jalankan Backend Python**:
   ```bash
   cd backend
   py -m pip install -r requirements.txt
   py main.py
   ```
   *(Catatan cerdas: Jika PostgreSQL belum aktif, backend otomatis menggunakan database lokal `homestudio_dev.db` sehingga Anda tetap bisa langsung coding tanpa error!)*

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
   - Guard RBAC berbasis decorator di Python (`require_permission`) dan visibility directive di Nuxt (`hasPermission`, `hasRole`).

2. **Video Editor & AI Clipper**:
   - Pemutar video dengan kontrol scrub & waktu realtime.
   - Pemotong Manual (Trim) menentukan detik mulai dan detik akhir.
   - **AI Auto-Clipper**: Menganalisis video dan otomatis memotong 3 segmen cuplikan terbaik (Hook Viral, Solusi Utama, Call to Action) dengan skor virality 85-98%.

3. **YouTube Publisher & Scheduler**:
   - Form metadata YouTube lengkap (Judul, Deskripsi, Tags, Kategori, Privasi: Public / Unlisted / Private).
   - Antrean proses upload dengan indikator persentase.
   - Tombol "Publish Sekarang" menghasilkan URL tonton YouTube langsung (`https://youtu.be/...`).

4. **Home CCTV Surveillance**:
   - Mode Grid 2x2 atau 1x1 fokus.
   - Live stream MJPEG langsung ke browser `<img src="/api/cctv/{id}/stream" />` dengan overlay timestamp digital dan radar scan.
   - Tombol Snapshot mengambil frame foto JPEG.
   - Tombol pengujian Sensor Alarm Deteksi Gerakan (Motion Detection Log).

5. **Home Network & Device Monitor**:
   - Indikator kecepatan Unduh (Download Mbps), Unggah (Upload Mbps), dan Latensi Rata-Rata (ms).
   - Fitur Penguji Ping ke IP lokal / domain (contoh `8.8.8.8`).
   - Fitur Pindai Jaringan (Subnet Sweep) mendeteksi perangkat router, workstation, smartphone, TV, dan CCTV di rumah.

6. **Desain CSS Style Theme**:
   - Tema hijau zamrud modern (*Emerald & Teal*), responsif, dan mendukung **Dark Mode / Light Mode** dengan sekali klik.
#   P r o j e c t - Y O U  
 