@echo off
cd /d "%~dp0"
echo [%date% %time%] Menjalankan pipeline...
python pipeline_monitoring.py
if errorlevel 1 (
  echo Pipeline gagal, email tidak dikirim.
  exit /b 1
)
python kirim_notifikasi.py
