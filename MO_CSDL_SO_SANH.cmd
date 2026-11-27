@echo off
chcp 65001 >nul
cd /d "%~dp0"
set "DB4S=C:\Program Files\DB Browser for SQLite\DB Browser for SQLite.exe"
if not exist "%DB4S%" (
  echo Chua cai DB Browser for SQLite: https://sqlitebrowser.org/dl/
  pause
  exit /b 1
)
if not exist "%~dp0du_lieu_nguon\m5_kho\data\kho_hang.db" (
  echo Chua co CSDL M5. Tao bang: python src\nguon\m5.py data\m5 du_lieu_nguon\m5 roi python src\nguon\m5_kho.py ...
  pause
  exit /b 1
)
rem Mo CSDL mo phong CHI DOC; tep so sanh tu ATTACH CSDL M5 (cung chi doc) voi ten m5.
start "" "%DB4S%" -R -s "%~dp0database\so_sanh_m5_mo_phong.sql" "%~dp0data\kho_hang.db"
