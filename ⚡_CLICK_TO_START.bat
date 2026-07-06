@echo off
chcp 65001 >nul
cls
echo.
echo ═══════════════════════════════════════════════════════════════════
echo                    ⚡ VIBESTUDIO QUICK START ⚡
echo ═══════════════════════════════════════════════════════════════════
echo.
echo Checking Docker...
echo.

docker ps >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Docker is not running!
    echo.
    echo 👉 PLEASE DO THIS FIRST:
    echo.
    echo    1. Open Docker Desktop application
    echo    2. Wait for green icon in system tray
    echo    3. Run this script again
    echo.
    echo Press any key to exit...
    pause >nul
    exit /b 1
)

echo ✅ Docker is ready!
echo.
echo Starting VibeStudio...
echo.

call START_HERE.bat
