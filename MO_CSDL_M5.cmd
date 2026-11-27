@echo off
chcp 65001 >nul
cd /d "%~dp0"
set "DB4S=C:\Program Files\DB Browser for SQLite\DB Browser for SQLite.exe"
if not exist "%~dp0du_lieu_nguon\m5_kho\data\kho_hang.db" (
  echo Chua co CSDL M5 du_lieu_nguon\m5_kho\data\kho_hang.db
  pause
  exit /b 1
)
rem Mo CSDL cua bo M5 CHI DOC, vao thang the Browse Data bang giao_dich_sach.
start "" "%DB4S%" -R -t giao_dich_sach "%~dp0du_lieu_nguon\m5_kho\data\kho_hang.db"
