@echo off
chcp 65001 >nul
echo.
echo ╔═══════════════════════════════════════════════════════════════════╗
echo ║                 VIBESTUDIO - QUICK START                          ║
echo ╚═══════════════════════════════════════════════════════════════════╝
echo.
echo [1/5] Checking Docker...
docker --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Docker not found! Please install Docker Desktop.
    pause
    exit /b 1
)

docker ps >nul 2>&1
if %errorlevel% neq 0 (
    echo.
    echo ❌ Docker Desktop is not running or needs restart!
    echo.
    echo 👉 ACTION REQUIRED:
    echo    1. Open Docker Desktop
    echo    2. Wait for it to fully start (green icon in system tray)
    echo    3. Run this script again
    echo.
    pause
    exit /b 1
)

echo ✅ Docker is running
echo.

echo [2/5] Stopping old containers...
docker-compose down >nul 2>&1
echo ✅ Done
echo.

echo [3/5] Building backend image (this may take 3-5 minutes first time)...
docker-compose build backend
if %errorlevel% neq 0 (
    echo ❌ Build failed! Check logs above.
    pause
    exit /b 1
)
echo ✅ Build complete
echo.

echo [4/5] Starting containers...
docker-compose up -d
if %errorlevel% neq 0 (
    echo ❌ Start failed! Check logs above.
    pause
    exit /b 1
)
echo ✅ Containers started
echo.

echo [5/5] Waiting for services to be ready...
timeout /t 5 /nobreak >nul
echo ✅ Services should be ready
echo.

echo ╔═══════════════════════════════════════════════════════════════════╗
echo ║                     🎉 SUCCESS!                                   ║
echo ╚═══════════════════════════════════════════════════════════════════╝
echo.
echo 📱 Frontend: http://localhost:3000
echo 🔧 Backend:  http://localhost:8000
echo 📚 API Docs: http://localhost:8000/docs
echo.
echo Opening browser...
timeout /t 2 /nobreak >nul
start http://localhost:3000
echo.
echo ℹ️  To view logs: docker-compose logs -f
echo ℹ️  To stop:      docker-compose down
echo.
pause
