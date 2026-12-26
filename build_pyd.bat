@echo off
setlocal EnableDelayedExpansion
cd /d "%~dp0"

if exist "build\.venv\Scripts\activate.bat" (
    call "build\.venv\Scripts\activate.bat"
) else if exist ".venv\Scripts\activate.bat" (
    call ".venv\Scripts\activate.bat"
)

echo ============================================================
echo  Building .pyd Modules - folder-tree-generator (Nuitka)
echo ============================================================

python -c "import nuitka" >nul 2>&1
if errorlevel 1 (
    echo [INFO] Nuitka belum terinstal, menginstal nuitka ...
    pip install nuitka ordered-set zstandard
    if errorlevel 1 (
        echo [ERROR] Gagal menginstal Nuitka.
        pause
        exit /b 1
    )
)

python scripts\build_pyd.py %*
if errorlevel 1 (
    echo.
    echo [ERROR] Proses build .pyd dengan Nuitka gagal.
    echo         Pastikan build\create_env.bat sudah dijalankan dan
    echo         Microsoft C++ Build Tools ^(atau flag --mingw64^) tersedia.
    pause
    exit /b 1
)

echo.
pause