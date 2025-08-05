@echo off
echo ========================================
echo    SETUP AMR ANALYTICS SYSTEM OFFLINE
echo ========================================
echo.

echo [1/4] Kiem tra Python...
python --version
if %errorlevel% neq 0 (
    echo ERROR: Python khong duoc cai dat!
    echo Vui long cai dat Python 3.11+ truoc khi chay script nay
    pause
    exit /b 1
)

echo [2/4] Tao virtual environment...
if not exist "venv" (
    python -m venv venv
    echo Virtual environment da duoc tao
) else (
    echo Virtual environment da ton tai
)

echo [3/4] Kich hoat virtual environment...
call venv\Scripts\activate

echo [4/4] Cai dat Python packages tu offline...
cd backend
pip install --no-index --find-links=packages -r requirements.txt
if %errorlevel% neq 0 (
    echo ERROR: Cai dat Python packages that bai!
    pause
    exit /b 1
)

echo.
echo ========================================
echo    SETUP HOAN TAT!
echo ========================================
echo.
echo De chay he thong:
echo 1. Backend: chay run_backend.bat
echo 2. Frontend: chay run_frontend.bat
echo.
pause 