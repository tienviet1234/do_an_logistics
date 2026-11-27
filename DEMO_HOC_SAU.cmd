@echo off
chcp 65001 >nul
title HUAN LUYEN HOC SAU (LSTM) TREN CARD DO HOA - CHAY THAT
cd /d "%~dp0"
set PYTHONIOENCODING=utf-8
echo Mo them cua so theo doi card do hoa (nvidia-smi, cap nhat moi 2 giay)...
start "CARD DO HOA - nvidia-smi" cmd /k nvidia-smi -l 2
echo.
echo Huan luyen LSTM that bang ma cua do an (src/mo_hinh_dl.py), khoang 4 phut.
echo.
python -u src\demo_hoc_sau.py --cell lstm
echo.
pause
