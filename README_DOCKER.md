# 🐳 VibeStudio Docker Quick Start

## ✅ Step 1: Add Your API Key

1. **Get your Gemini API key** from: https://aistudio.google.com/apikey

2. **Edit `backend\.env`** and replace:
   ```env
   GOOGLE_API_KEY=your_gemini_api_key_here
   ```
   
   With your actual key:
   ```env
   GOOGLE_API_KEY=AIzaSy...your-actual-key-here
   ```

## 🚀 Step 2: Start Application

### Option A: Use Helper Script (Recommended)
```bash
docker-dev.bat
```

### Option B: Manual Commands
```bash
# Build and start
docker-compose up -d

# View logs
docker-compose logs -f
```

## 🌐 Step 3: Access Application

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Health Check**: http://localhost:8000/api/health
- **API Docs (Swagger)**: http://localhost:8000/docs

## 🧪 Step 4: Test

```bash
# Run tests in Docker
docker-test.bat

# Or manually:
docker-compose exec backend pytest tests/ -v
```

## 🛑 Stop Application

```bash
docker-stop.bat

# Or:
docker-compose down
```

## 📊 Useful Commands

### View Logs
```bash
# All services
docker-compose logs -f

# Backend only
docker-compose logs -f backend

# Frontend only
docker-compose logs -f frontend
```

### Restart Services
```bash
# Restart all
docker-compose restart

# Restart backend only
docker-compose restart backend
```

### Access Shell
```bash
# Backend shell
docker-compose exec backend bash

# Frontend shell
docker-compose exec frontend sh
```

### Rebuild
```bash
# Rebuild everything
docker-compose build

# Rebuild backend only
docker-compose build backend
```

## 🔍 Troubleshooting

### Problem: "GOOGLE_API_KEY not found"
**Solution**: Edit `backend\.env` and add your API key

### Problem: "Port already in use"
**Solution**:
```bash
# Stop existing containers
docker-compose down

# Or change ports in docker-compose.yml
```

### Problem: Backend won't start
**Solution**:
```bash
# Check logs
docker-compose logs backend

# Rebuild
docker-compose build backend --no-cache
docker-compose up -d
```

### Problem: Changes not reflecting
**Solution**: Code changes auto-reload, but if not:
```bash
docker-compose restart backend
```

## 📝 Development Workflow

1. **Edit Code** - Changes auto-reload (no restart needed)
2. **View Logs** - `docker-compose logs -f`
3. **Test Changes** - Visit http://localhost:3000
4. **Run Tests** - `docker-test.bat`

## ✨ What's Running?

When you start with docker-compose, you get:

- **Backend Container**:
  - Python 3.12
  - FastAPI app on port 8000
  - Uvicorn with auto-reload
  - All Python dependencies installed
  
- **Frontend Container**:
  - Node.js 20
  - Next.js 14 dev server on port 3000
  - Hot Module Replacement (HMR)
  - Auto-recompile on changes

Both containers share volumes with your local files, so edits sync automatically!

## 🎯 Next Steps

Once running:

1. Test the 3 demo prompts in UI
2. Check `/api/health` endpoint
3. Browse API docs at `/docs`
4. Run the test suite
5. Try building your first agent!

---

**Need Help?** Check `DOCKER_SETUP.md` for detailed troubleshooting.
