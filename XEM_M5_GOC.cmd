@echo off
chcp 65001 >nul
title XEM BO M5 GOC
cd /d "%~dp0"
set PYTHONIOENCODING=utf-8
rem Chi doc: in tep goc, 10 cua hang cua 1 ma, tong, ban da chuyen doi va doi chieu ca 121 ma (khoang 1 phut).
python src\xem_m5_goc.py %*
pause
