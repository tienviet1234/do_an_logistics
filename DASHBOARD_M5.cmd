@echo off
chcp 65001 >nul
title DASHBOARD M5 (port 8503) - DONG CUA SO NAY = TAT
cd /d "%~dp0"
rem Cung dashboard, doc CSDL cua bo M5 thay vi bo mo phong. Chay song song duoc voi dashboard mo phong (8501).
set "KHO_GOC=%~dp0du_lieu_nguon\m5_kho"
start "" http://localhost:8503
python -m streamlit run app\dashboard.py --server.port 8503 --server.headless true --browser.gatherUsageStats=false
pause
