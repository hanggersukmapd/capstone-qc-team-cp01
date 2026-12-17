@echo off
setlocal
cd /d "%~dp0"

echo ============================================================
echo   DEMO QC INSPEKSI - MODE REPLAY GROUND TRUTH
echo ============================================================
echo.
echo   Label yang ditampilkan = LABEL ASLI dataset.
echo   Bukan prediksi model.
echo.
echo   Browser akan terbuka otomatis:  http://127.0.0.1:8012
echo   Tunggu 10-30 detik (model sedang dimuat).
echo.
echo   Untuk berhenti: jalankan STOP_DEMO.bat
echo ============================================================
echo.

if not exist ".venv\Scripts\python.exe" (
    echo [GAGAL] .venv\Scripts\python.exe tidak ditemukan.
    echo         Jalankan file ini dari folder proyek capstone-qc-team.
    echo.
    pause
    exit /b 1
)

set GT_MODE=1
set PORT=8012
start "" /b ".venv\Scripts\pythonw.exe" app\server.py

:wait
ping -n 2 127.0.0.1 >nul
curl -s -o nul http://127.0.0.1:8012/api/health || goto wait

start "" http://127.0.0.1:8012
exit /b 0
