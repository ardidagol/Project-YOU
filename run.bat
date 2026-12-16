@echo off
title Project YOU Launcher
color 0A
cls
echo =========================================================================
echo               PROJECT YOU SUITE - LAUNCHER MENU
echo       Python (FastAPI + OOP DAL) & Nuxt 3 (Emerald Theme)
echo =========================================================================
echo.
echo  [1] Jalankan Semua dengan Docker Compose (Butuh Docker Desktop Aktif)
echo  [2] Jalankan Fullstack Lokal Otomatis (Tanpa Docker - Buka Backend & Frontend)
echo  [3] Jalankan Backend Python Saja (Lokal port 8000)
echo  [4] Jalankan Frontend Nuxt Saja (Lokal port 3000)
echo  [5] Hentikan Semua Container Docker
echo  [6] Keluar
echo.
echo =========================================================================
set /p choice="Pilih opsi [1-6]: "

if "%choice%"=="1" (
    echo.
    echo Menjalankan Docker Compose build ^& up...
    echo (Pastikan aplikasi Docker Desktop sudah dibuka di Windows!)
    docker compose up --build
    if %errorlevel% neq 0 (
        echo.
        echo [ERROR] Docker Compose gagal dijalankan.
        echo Tips: Pastikan Docker Desktop aktif, atau jalankan opsi [5] untuk membersihkan container lama.
        echo Atau gunakan opsi [2] untuk menjalankan secara lokal tanpa Docker.
        echo.
    )
    pause
    goto end
)

if "%choice%"=="2" (
    echo.
    echo Menjalankan Fullstack Lokal (Backend Python + Frontend Nuxt)...
    start "Project YOU - Backend Python" cmd /k "cd backend && .venv\Scripts\python main.py"
    start "Project YOU - Frontend Nuxt" cmd /k "cd frontend && npm run dev"
    echo.
    echo [SUKSES] Backend Python dan Frontend Nuxt sedang berjalan di jendela terpisah!
    echo Backend API : http://localhost:8000/docs
    echo Frontend UI : http://localhost:3000
    echo.
    pause
    goto end
)

if "%choice%"=="3" (
    echo.
    cd backend
    if not exist ".venv" (
        echo Membuat virtual environment backend...
        py -m venv .venv
    )
    echo Memasang/memverifikasi dependensi backend...
    .venv\Scripts\pip install -r requirements.txt
    echo Menjalankan backend Python FastAPI...
    .venv\Scripts\python main.py
    pause
    goto end
)

if "%choice%"=="4" (
    echo.
    cd frontend
    echo Menjalankan server dev Nuxt 3...
    npm run dev
    pause
    goto end
)

if "%choice%"=="5" (
    echo.
    echo Menghentikan Docker Container...
    docker compose down
    pause
    goto end
)

:end
