@echo off
chcp 65001 >nul
title DASHBOARD - DUNG DONG CUA SO NAY KHI DANG BAO CAO
cd /d "%~dp0"
echo Mo trang dieu khien bao cao tien do va bat dashboard (http://localhost:8501).
echo Dong cua so nay = tat dashboard.
start "" "%~dp0trinh_bay\bao_cao_tien_do.html"
python -m streamlit run app\dashboard.py --server.port 8501 --server.headless true --browser.gatherUsageStats=false
pause
