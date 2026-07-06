# ⚡ VIBESTUDIO - QUICK START

## 🎯 You Are Here

**Project Location**: `D:\vibestudio` (copied, ready to use)  
**Status**: 80% complete, ready to build  
**Time Needed**: 5-10 minutes to start

---

## 🚀 3 Commands to Start

Open PowerShell/Terminal in `D:\vibestudio`:

```bash
# 1. Build (3-5 minutes, only needed once)
docker-compose build backend

# 2. Start (1 minute)
docker-compose up -d

# 3. Check (instant)
docker-compose ps
```

**Done!** Visit http://localhost:3000

---

## 🌐 URLs

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **Health Check**: http://localhost:8000/api/health
- **API Docs**: http://localhost:8000/docs

---

## 🧪 Test It Works

### Option 1: Browser
1. Go to http://localhost:3000
2. Click a demo prompt
3. Watch 5 agents stream
4. Download ZIP

### Option 2: curl
```bash
curl http://localhost:8000/api/health
# Should return: {"status":"ok"}
```

---

## 🛑 Stop Containers

```bash
docker-compose down
```

---

## 🔄 Restart (if needed)

```bash
docker-compose restart backend
```

---

## 📝 View Logs

```bash
docker-compose logs -f backend
```

Press `Ctrl+C` to exit logs (containers keep running)

---

## 🐛 Troubleshooting

### Problem: Build fails
```bash
# Restart Docker Desktop
# Then retry:
docker-compose build backend --no-cache
```

### Problem: Port in use
```bash
docker-compose down
netstat -ano | findstr :8000
# Kill process if needed
```

### Problem: Container won't start
```bash
docker-compose logs backend --tail=50
# Read error, fix, then:
docker-compose restart backend
```

---

## 📚 Full Documentation

- `MIGRATION_GUIDE.md` - Complete step-by-step guide
- `WORK_SUMMARY.md` - What was done
- `IMPLEMENTATION_PLAN.md` - Detailed plan (20 sections)
- `DOCKER_SETUP.md` - Docker troubleshooting

---

## ✅ Success Checklist

- [ ] Opened terminal in `D:\vibestudio`
- [ ] Ran `docker-compose build backend`
- [ ] Ran `docker-compose up -d`
- [ ] Checked `docker-compose ps` shows 2 running containers
- [ ] Visited http://localhost:3000 (shows home page)
- [ ] Tested http://localhost:8000/api/health (returns ok)
- [ ] Tried a demo prompt (streaming works)
- [ ] Downloaded generated agent (ZIP file)

---

## 🎬 Next: Demo Video

Once everything works, follow `docs/DEMO_SCRIPT.md` to record your 5-minute video.

---

That's it! Simple as 1-2-3. 🚀
