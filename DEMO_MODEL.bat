@echo off
cd /d "%~dp0"
echo ============================================================
echo   DEMO QC INSPEKSI - MODE MODEL (DINOv2)
echo ============================================================
echo.
echo   PERINGATAN:
echo   Checkpoint dinov2_semi_10shot_s42.pt saat ini DEGENERATE.
echo   Model memprediksi Background 100%% pada semua foto, sehingga
echo   SEMUA part akan dinyatakan ACCEPT.
echo.
echo   Ini bukan kualitas model. Ini bug yang sudah diaudit di
echo   docs\audit_dinov2_semi_10shot.md
echo.
echo   Untuk demo berlabel asli, pakai DEMO.bat
echo ============================================================
echo.

if not exist ".venv\Scripts\python.exe" (
    echo [GAGAL] .venv\Scripts\python.exe tidak ditemukan.
    echo         Jalankan dari folder project capstone-qc-team.
    pause
    exit /b 1
)

".venv\Scripts\python.exe" -c "import torch" 2>nul
if errorlevel 1 (
    echo [GAGAL] torch belum terpasang. Jalankan dulu:
    echo         .venv\Scripts\pip.exe install torch --index-url https://download.pytorch.org/whl/cpu
    pause
    exit /b 1
)

set PORT=8014
echo Memuat model, pertama kali bisa 30-60 detik...
echo Setelah muncul "Application startup complete", buka:
echo    http://127.0.0.1:8014
echo.
echo Untuk berhenti: tekan Ctrl+C di jendela ini.
echo ============================================================
echo.

".venv\Scripts\python.exe" app\server.py
pause
