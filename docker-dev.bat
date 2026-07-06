@echo off
echo ========================================
echo   VibeStudio - Docker Development Setup
echo ========================================
echo.

REM Check if .env exists
if not exist "backend\.env" (
    echo [1/4] Creating backend/.env from .env.example...
    copy "backend\.env.example" "backend\.env"
    echo.
    echo WARNING: Please edit backend/.env and add your GOOGLE_API_KEY
    echo Press any key after you've added the API key...
    pause
) else (
    echo [1/4] backend/.env already exists
)

echo.
echo [2/4] Building Docker images...
docker-compose build

echo.
echo [3/4] Starting containers...
docker-compose up -d

echo.
echo [4/4] Showing logs (Ctrl+C to exit logs, containers keep running)...
echo.
echo ========================================
echo   Backend:  http://localhost:8000
echo   Frontend: http://localhost:3000
echo   Health:   http://localhost:8000/api/health
echo ========================================
echo.

docker-compose logs -f
