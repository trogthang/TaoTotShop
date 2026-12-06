@echo off
chcp 65001 >nul
title Cai dat Monocular FCW
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo [1/2] Tao moi truong ao .venv ...
    py -3 -m venv .venv 2>nul || python -m venv .venv
    if errorlevel 1 (
        echo Khong tim thay Python. Hay cai Python 3.10 - 3.12 tu python.org roi chay lai.
        pause
        exit /b 1
    )
) else (
    echo [1/2] Da co moi truong .venv
)

echo [2/2] Cai thu vien (lan dau mat 10-20 phut) ...
".venv\Scripts\python.exe" -m pip install --upgrade pip
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 (
    echo Cai dat loi. Xem thong bao phia tren.
    pause
    exit /b 1
)
echo.
echo Xong. Bam dup run.bat de chay he thong.
pause
