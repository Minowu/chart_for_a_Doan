@echo off
echo ========================================
echo    TAO OFFLINE PACKAGE
echo ========================================
echo.

set PACKAGE_NAME=amr_analytics_offline_%date:~-4,4%%date:~-10,2%%date:~-7,2%

echo [1/4] Tao thu muc package...
if not exist "%PACKAGE_NAME%" mkdir "%PACKAGE_NAME%"

echo [2/4] Copy source code...
xcopy /E /I /Y backend "%PACKAGE_NAME%\backend"
xcopy /E /I /Y frontend "%PACKAGE_NAME%\frontend"
copy README.md "%PACKAGE_NAME%\"
copy huong_dan_chay_offline.txt "%PACKAGE_NAME%\"
copy setup_offline.bat "%PACKAGE_NAME%\"
copy run_backend.bat "%PACKAGE_NAME%\"
copy run_frontend.bat "%PACKAGE_NAME%\"

echo [3/4] Copy Python packages...
if exist "backend\packages" (
    xcopy /E /I /Y backend\packages "%PACKAGE_NAME%\backend\packages"
) else (
    echo WARNING: Thu muc packages khong ton tai!
)

echo [4/4] Tao file huong dan...
echo # HUONG DAN CAI DAT OFFLINE > "%PACKAGE_NAME%\HUONG_DAN_CAI_DAT.txt"
echo. >> "%PACKAGE_NAME%\HUONG_DAN_CAI_DAT.txt"
echo 1. Cai dat Python 3.11+ >> "%PACKAGE_NAME%\HUONG_DAN_CAI_DAT.txt"
echo 2. Chay setup_offline.bat >> "%PACKAGE_NAME%\HUONG_DAN_CAI_DAT.txt"
echo 3. Chay run_backend.bat >> "%PACKAGE_NAME%\HUONG_DAN_CAI_DAT.txt"
echo 4. Chay run_frontend.bat >> "%PACKAGE_NAME%\HUONG_DAN_CAI_DAT.txt"
echo. >> "%PACKAGE_NAME%\HUONG_DAN_CAI_DAT.txt"
echo Luu y: May phai co Python 3.11+ de chay he thong >> "%PACKAGE_NAME%\HUONG_DAN_CAI_DAT.txt"

echo.
echo ========================================
echo    PACKAGE DA DUOC TAO!
echo ========================================
echo Package: %PACKAGE_NAME%
echo.
echo De gui sang may khac:
echo 1. Nen thu muc %PACKAGE_NAME%
echo 2. Copy file .zip sang may dich
echo 3. Giai nen va chay setup_offline.bat
echo.
pause 