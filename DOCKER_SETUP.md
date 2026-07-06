# 🐳 Docker Setup Guide

## Quick Start

### 1. Prerequisites
- Docker Desktop installed and running
- Get your Gemini API key from: https://aistudio.google.com/apikey

### 2. Setup

1. **Add your API key** to `backend/.env`:
   ```env
   GOOGLE_API_KEY=your_actual_api_key_here
   ```

2. **Start the application**:
   ```bash
   docker-dev.bat
   ```

3. **Open your browser**:
   - Frontend: http://localhost:3000
   - Backend: http://localhost:8000
   - API Health: http://localhost:8000/api/health
   - API Docs: http://localhost:8000/docs

### 3. Stop

```bash
docker-stop.bat
```

### 4. Run Tests

```bash
docker-test.bat
```

## Manual Commands

### Build images
```bash
docker-compose build
```

### Start services
```bash
docker-compose up -d
```

### View logs
```bash
docker-compose logs -f
```

### Stop services
```bash
docker-compose down
```

### Run tests
```bash
docker-compose exec backend pytest tests/ -v
```

### Access backend shell
```bash
docker-compose exec backend bash
```

### Access frontend shell
```bash
docker-compose exec frontend sh
```

## Troubleshooting

### Port already in use
```bash
# Check what's using port 8000
netstat -ano | findstr :8000

# Stop existing containers
docker-compose down

# Or change ports in docker-compose.yml
```

### Container won't start
```bash
# View logs
docker-compose logs backend
docker-compose logs frontend

# Rebuild from scratch
docker-compose down
docker-compose build --no-cache
docker-compose up
```

### API key not working
1. Verify the key in `backend/.env`
2. Make sure no extra spaces
3. Restart containers: `docker-compose restart backend`

## Development Workflow

1. **Edit code** - Changes auto-reload in both backend and frontend
2. **View logs** - `docker-compose logs -f`
3. **Run tests** - `docker-test.bat`
4. **Restart if needed** - `docker-compose restart backend`

## Notes

- Backend code changes trigger uvicorn auto-reload
- Frontend code changes trigger Next.js Fast Refresh
- Volumes are mounted, so all changes persist
- `node_modules` and `.next` are excluded from sync for performance
