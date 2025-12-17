@echo off
REM Script untuk menjalankan aplikasi dengan virtual environment yang benar

echo ================================================
echo   Menjalankan Aplikasi Cuaca Jurnal
echo ================================================
echo.

REM Pindah ke directory aplikasi
cd /d "%~dp0"

REM Stop proses Python yang lama (jika ada)
echo [1/4] Membersihkan proses lama...
taskkill /F /IM python.exe >nul 2>&1
timeout /t 2 /nobreak >nul

REM Aktivasi virtual environment
echo [2/4] Mengaktifkan virtual environment...
call venv_new\Scripts\activate.bat

REM Install dependencies jika ada yang kurang
echo [3/4] Memeriksa dependencies...
pip install -q -r requirements.txt

REM Jalankan aplikasi
echo [4/4] Menjalankan aplikasi...
echo.
echo ================================================
echo   Aplikasi berjalan di: http://localhost:5000
echo   Tekan Ctrl+C untuk stop
echo ================================================
echo.
echo PENTING: Jika baru pertama kali jalankan atau ada error,
echo          silakan LOGOUT dan LOGIN lagi di browser!
echo.

python manage.py

