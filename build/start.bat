@echo off
setlocal EnableDelayedExpansion
cd /d "%~dp0"

if exist ".venv\Scripts\activate.bat" (
    call ".venv\Scripts\activate.bat"
) else if exist "..\.venv\Scripts\activate.bat" (
    call "..\.venv\Scripts\activate.bat"
)

set "FORCE_DEV=0"
if /I "%~1"=="--dev" set "FORCE_DEV=1"

set "HAS_PYD=0"
for %%F in (main*.pyd) do (
    set "HAS_PYD=1"
    goto :check_done
)
:check_done

if "%FORCE_DEV%"=="0" if "%HAS_PYD%"=="1" if exist "launch.py" (
    echo [START] Menjalankan aplikasi dalam mode BUILD ^(.pyd Nuitka^)...
    python launch.py
    if errorlevel 1 (
        echo [ERROR] Aplikasi berhenti dengan error.
        pause
        exit /b 1
    )
    exit /b 0
)

if exist "..\main.py" if exist "..\src" (
    echo [START] File .pyd belum ditemukan ^(atau mode --dev aktif^), menjalankan dari source ...
    set "PYTHONPATH=%~dp0.."
    python ..\main.py
    if errorlevel 1 (
        echo [ERROR] Gagal menjalankan aplikasi dari source.
        pause
        exit /b 1
    )
    exit /b 0
)

echo [ERROR] File binary main*.pyd tidak ditemukan di folder build\.
pause
exit /b 1