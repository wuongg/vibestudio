@echo off
echo ========================================
echo   VibeStudio - Auto Start Script
echo ========================================
echo.

REM Check if we're in D:\vibestudio
cd /d D:\vibestudio 2>nul
if errorlevel 1 (
    echo ERROR: D:\vibestudio not found!
    echo Please ensure project was copied there.
    pause
    exit /b 1
)

echo [1/5] Checking Docker...
docker --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Docker not found! Please install Docker Desktop.
    pause
    exit /b 1
)

echo [2/5] Stopping old containers...
docker-compose down 2>nul

echo [3/5] Building backend (this takes 3-5 minutes)...
docker-compose build backend
if errorlevel 1 (
    echo ERROR: Build failed!
    echo Try: Restart Docker Desktop and run this script again
    pause
    exit /b 1
)

echo [4/5] Starting containers...
docker-compose up -d
if errorlevel 1 (
    echo ERROR: Start failed!
    docker-compose logs backend
    pause
    exit /b 1
)

echo [5/5] Checking status...
timeout /t 3 >nul
docker-compose ps

echo.
echo ========================================
echo   SUCCESS! VibeStudio is running!
echo ========================================
echo.
echo Frontend: http://localhost:3000
echo Backend:  http://localhost:8000
echo Health:   http://localhost:8000/api/health
echo.
echo View logs: docker-compose logs -f
echo Stop:      docker-compose down
echo.

REM Open browser automatically
start http://localhost:3000

echo Press any key to view logs (Ctrl+C to exit)...
pause >nul

docker-compose logs -f
