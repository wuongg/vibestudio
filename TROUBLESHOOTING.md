# 🔧 TROUBLESHOOTING GUIDE

## 🚨 Current Issue: Docker Desktop Needs Restart

Your Docker daemon is showing a **500 Internal Server Error**, which typically means:
- Docker Desktop needs to be restarted
- OR the daemon crashed and needs manual restart

### ⚡ Quick Fix (60 seconds):

1. **Find Docker Desktop icon** in your system tray (bottom-right corner)
2. **Right-click** on it
3. **Select "Restart"**
4. **Wait** for the icon to turn green/white (means Docker is ready)
5. **Run**: `START_HERE.bat` in this folder

---

## 🎯 Three Ways to Run VibeStudio

### Option 1: From Current Location (Unicode Path) ⚠️

**Status**: Working with Docker, but Docker needs restart first

```bash
# After restarting Docker Desktop:
cd "d:\Dự Án Nuôi Em\vibestudio"
.\START_HERE.bat
```

**Pros**: 
- Can access this location
- Docker handles Unicode inside containers

**Cons**:
- Path has Vietnamese characters
- May cause issues with some tools

---

### Option 2: From Clean Path (Recommended) ✅

**Status**: Project already copied to `D:\vibestudio`

```bash
cd D:\vibestudio
.\AUTO_START.bat
```

**Pros**:
- Clean ASCII path
- No Unicode issues
- Same files, better compatibility

**Cons**:
- Kiro agent cannot access this location directly
- You must run commands manually

---

### Option 3: Manual Docker Commands 🔧

If batch scripts don't work:

```bash
# 1. Navigate
cd "d:\Dự Án Nuôi Em\vibestudio"

# 2. Stop old containers
docker-compose down

# 3. Build backend
docker-compose build backend

# 4. Start everything
docker-compose up -d

# 5. Check status
docker-compose ps

# 6. View logs
docker-compose logs -f backend
```

---

## 🐛 Common Issues & Solutions

### Issue: "Docker is not running"

**Error**: `Cannot connect to the Docker daemon`

**Solution**:
```bash
# 1. Open Docker Desktop application
# 2. Wait for green icon in system tray
# 3. Run: docker ps
# 4. Should see empty list (not error)
```

---

### Issue: "Port already in use"

**Error**: `port is already allocated` or `address already in use`

**Solution**:
```bash
# Check what's using ports
netstat -ano | findstr :8000
netstat -ano | findstr :3000

# Kill processes (replace <PID> with actual number)
taskkill /PID <PID> /F

# Or stop Docker containers
docker-compose down
```

---

### Issue: "Build failed"

**Error**: Various Docker build errors

**Solution**:
```bash
# Clean build with no cache
docker-compose build backend --no-cache

# If still fails, check:
# 1. Internet connection (downloads packages)
# 2. Disk space (build is ~2.5GB)
# 3. Docker Desktop settings (increase resources)
```

---

### Issue: "Container starts then stops"

**Error**: Container exits immediately

**Solution**:
```bash
# Check logs to see the error
docker-compose logs backend --tail=50

# Common causes:
# - Missing .env file
# - Invalid API key
# - Import errors in code
```

---

### Issue: "502 Bad Gateway" in browser

**Error**: Frontend loads but API calls fail

**Solution**:
```bash
# 1. Check backend is running
docker-compose ps

# 2. Check backend logs
docker-compose logs backend --tail=30

# 3. Check health endpoint
curl http://localhost:8000/api/health

# 4. Restart backend if needed
docker-compose restart backend
```

---

### Issue: "Cannot access D:\vibestudio"

**Error**: Kiro agent shows "Access denied"

**Solution**:
This is expected - Kiro workspace is restricted to `d:\Dự Án Nuôi Em\vibestudio`

**What you can do**:
1. Navigate to `D:\vibestudio` in Windows Explorer
2. Double-click `AUTO_START.bat`
3. Or open PowerShell in that folder and run commands manually

---

### Issue: "Unicode errors with Python"

**Error**: `UnicodeDecodeError: 'charmap' codec can't decode byte`

**Solution**:
This happens with the path `Dự Án Nuôi Em`. Two options:

1. **Use Docker** (recommended) - Docker handles this internally
2. **Use clean path** - Run from `D:\vibestudio` instead

---

## 🧪 Verification Steps

After starting, verify everything works:

### 1. Check Containers
```bash
docker-compose ps
```
Should show:
- `vibestudio-backend-1` - Up, port 8000
- `vibestudio-frontend-1` - Up, port 3000

### 2. Check Backend Health
```bash
curl http://localhost:8000/api/health
```
Should return: `{"status":"ok"}`

### 3. Check Frontend
Open: http://localhost:3000
Should see: VibeStudio home page with demo prompts

### 4. Check API Docs
Open: http://localhost:8000/docs
Should see: Swagger UI with API endpoints

### 5. Test Streaming
1. Go to http://localhost:3000
2. Click "📮 Slack Standup" demo
3. Should see 5 agents streaming responses:
   - PlannerAgent
   - ArchitectAgent
   - CoderAgent
   - CriticAgent
   - DeployAgent

---

## 📊 System Requirements

### Docker Desktop
- Version: 4.0 or higher
- Memory: 4GB minimum, 8GB recommended
- Disk: 10GB free space
- Windows: WSL2 enabled

### Check Your Setup
```bash
# Docker version
docker --version

# Docker Compose version
docker-compose --version

# Available memory
docker system info | findstr Memory

# Available disk
docker system df
```

---

## 🆘 Last Resort: Clean Restart

If nothing works, nuclear option:

```bash
# 1. Stop everything
docker-compose down -v

# 2. Remove all containers, images, volumes
docker system prune -a --volumes

# 3. Restart Docker Desktop

# 4. Rebuild from scratch
cd "d:\Dự Án Nuôi Em\vibestudio"
docker-compose build backend --no-cache
docker-compose up -d
```

⚠️ **Warning**: This deletes ALL Docker data, not just VibeStudio!

---

## 📞 Quick Reference

| Command | What It Does |
|---------|-------------|
| `docker-compose ps` | Show running containers |
| `docker-compose logs backend` | Show backend logs |
| `docker-compose logs -f` | Follow all logs (live) |
| `docker-compose restart backend` | Restart backend only |
| `docker-compose down` | Stop all containers |
| `docker-compose up -d` | Start all containers |
| `docker-compose build backend` | Rebuild backend image |

---

## ✅ What To Do Right Now

Based on the error `500 Internal Server Error for API route`:

1. **Restart Docker Desktop** (most important!)
   - Right-click Docker icon in system tray
   - Click "Restart"
   - Wait 30 seconds

2. **Run the startup script**:
   ```bash
   cd "d:\Dự Án Nuôi Em\vibestudio"
   .\START_HERE.bat
   ```

3. **If that works**: Test the demos!

4. **If that fails**: Try from clean path:
   ```bash
   cd D:\vibestudio
   .\AUTO_START.bat
   ```

---

## 🎯 Success Criteria

You'll know it's working when:

✅ `docker-compose ps` shows 2 containers running  
✅ http://localhost:8000/api/health returns `{"status":"ok"}`  
✅ http://localhost:3000 shows VibeStudio UI  
✅ Clicking a demo shows 5 agents streaming  

---

## ⏰ Time Estimate

- Docker restart: **30 seconds**
- First build: **3-5 minutes**
- Subsequent starts: **10 seconds**
- Total first-time setup: **6 minutes max**

---

**You're 99% done! Just restart Docker and run START_HERE.bat!** 🚀
