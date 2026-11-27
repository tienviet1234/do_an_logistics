@echo off
chcp 65001 >nul
cd /d "%~dp0"
set "DB4S=C:\Program Files\DB Browser for SQLite\DB Browser for SQLite.exe"
if not exist "%DB4S%" (
  echo Chua cai DB Browser for SQLite: https://sqlitebrowser.org/dl/
  pause
  exit /b 1
)
rem -R: mo CHI DOC (khong sua duoc du lieu). -s: nap tep truy van trinh bay vao the Execute SQL.
start "" "%DB4S%" -R -s "%~dp0database\truy_van_trinh_bay.sql" "%~dp0data\kho_hang.db"
