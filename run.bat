@echo off
title Quan ly phong kham
cd /d "%~dp0"

echo ===================================================
echo   Dang khoi dong Quan ly phong kham...
echo ===================================================

if exist ".venv\Scripts\python.exe" (
    echo [INFO] Dang chay voi moi truong ao .venv...
    ".venv\Scripts\python.exe" main.py
    goto FINISH
)

if exist "venv\Scripts\python.exe" (
    echo [INFO] Dang chay voi moi truong ao venv...
    "venv\Scripts\python.exe" main.py
    goto FINISH
)

py -3 --version >nul 2>&1
if %errorlevel% equ 0 (
    echo [INFO] Dang chay voi Python launcher (py)...
    py -3 main.py
    goto FINISH
)

python --version >nul 2>&1
if %errorlevel% equ 0 (
    echo [INFO] Dang chay voi python he thong...
    python main.py
    goto FINISH
)

echo.
echo [LOI] Khong tim thay Python tren he thong!
echo Vui long cai dat Python hoac kiem tra lai thu muc .venv
echo.

:FINISH
if %errorlevel% neq 0 (
    echo.
    echo [LOI] Chuong trinh dung voi ma loi: %errorlevel%
)

echo.
pause
