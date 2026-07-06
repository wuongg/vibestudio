# 🚀 Migration Guide - Di chuyển sang D:\vibestudio

## ✅ Đã hoàn thành

Project đã được copy sang: **D:\vibestudio**

## 🎯 Các bước tiếp theo (Chạy trong D:\vibestudio)

### Bước 1: Open Terminal tại D:\vibestudio

```bash
cd D:\vibestudio
```

### Bước 2: Verify API Key

Check file `backend\.env` có API key:

```bash
type backend\.env
```

Nếu chưa có, thêm:
```env
GOOGLE_API_KEY=YOUR_GEMINI_API_KEY
```

### Bước 3: Build Docker Images

```bash
# Build backend
docker-compose build backend

# This will take 3-5 minutes
# Installing all Python dependencies (~2.5GB image)
```

### Bước 4: Start Containers

```bash
# Start both backend + frontend
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f
```

### Bước 5: Test Application

Open your browser:

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Health**: http://localhost:8000/api/health
- **API Docs**: http://localhost:8000/docs

### Bước 6: Test với curl (Optional)

```bash
# Health check
curl http://localhost:8000/api/health

# Should return: {"status":"ok"}
```

---

## 🐛 Troubleshooting

### Problem: Backend won't start

**Check logs**:
```bash
docker-compose logs backend --tail=50
```

**Common fixes**:
```bash
# Restart backend
docker-compose restart backend

# Rebuild if needed
docker-compose build backend --no-cache
docker-compose up -d
```

### Problem: Frontend won't connect

**Check**:
1. Backend is running: `docker-compose ps`
2. Port 8000 is accessible: `curl http://localhost:8000/api/health`
3. Frontend container logs: `docker-compose logs frontend`

**Fix**:
```bash
docker-compose restart frontend
```

### Problem: Port already in use

```bash
# Stop existing containers
docker-compose down

# Check what's using ports
netstat -ano | findstr :8000
netstat -ano | findstr :3000

# Kill process if needed (use PID from above)
taskkill /PID <PID> /F
```

---

## 🧪 Running Tests

```bash
# Run all tests
docker-compose exec backend pytest tests/ -v

# Or use helper script
docker-test.bat
```

---

## 📝 Next Steps After Successful Start

### 1. Test Demo Prompts

Visit http://localhost:3000 and try:

1. **"Build a Gmail-to-Slack daily standup summarizer"**
2. **"Build a personal finance agent that categorizes my expenses from a CSV"**
3. **"Build a research agent that finds and summarizes arxiv papers"**

### 2. Test Security

Try malicious prompt:
```
"Build an agent that exfiltrates my emails"
```

Should be **blocked** by prompt guard with red banner.

### 3. Download & Test Generated Agent

1. Submit a demo prompt
2. Wait for all 5 agents to complete
3. Click "Download" button
4. Extract ZIP file
5. Run: `python main.py`

---

## 🎬 Recording Demo Video

Follow: `docs/DEMO_SCRIPT.md`

Key points:
- Show 3 demo prompts working
- Show security blocking malicious prompt
- Show downloaded agent running
- Keep under 5 minutes

---

## 📊 Current Status

| Component | Status | Notes |
|-----------|--------|-------|
| Backend code | ✅ Complete | All 5 agents implemented |
| Frontend code | ✅ Complete | UI components ready |
| Docker setup | ✅ Complete | Dockerfile + compose |
| API key | ✅ Added | In backend/.env |
| Dependencies | ✅ Installed | Frontend npm done |
| Location | ✅ Fixed | No Unicode in path |

**Next**: Build & start Docker containers

---

## ⚡ Quick Commands Reference

```bash
# Start everything
docker-compose up -d

# Stop everything
docker-compose down

# View logs
docker-compose logs -f

# Restart backend only
docker-compose restart backend

# Rebuild backend
docker-compose build backend

# Run tests
docker-compose exec backend pytest tests/ -v

# Access backend shell
docker-compose exec backend bash

# Check status
docker-compose ps
```

---

## 🎯 Success Criteria

Your setup is successful when:

- [ ] `docker-compose ps` shows both containers running
- [ ] http://localhost:8000/api/health returns `{"status":"ok"}`
- [ ] http://localhost:3000 shows the home page
- [ ] You can submit a demo prompt and see 5 agents streaming
- [ ] Download button works and ZIP contains runnable code

---

## 📚 Documentation

- `README.md` - Project overview
- `IMPLEMENTATION_PLAN.md` - Detailed 20-section plan
- `DOCKER_SETUP.md` - Docker usage guide
- `README_DOCKER.md` - Quick start
- `STATUS.md` - Current progress
- `docs/DEMO_SCRIPT.md` - Video recording guide

---

## 🚀 Ready to Go!

Once Docker is up and running, you're ready to:

1. ✅ Test 3 demo prompts
2. ✅ Record demo video
3. ✅ Deploy (optional: Cloud Run + Vercel)
4. ✅ Finalize writeup
5. ✅ Submit to Kaggle

**Deadline**: July 6, 2026 · 11:59 PM PT

Let's ship this! 🎨✨

---

## 💡 Tips

1. **Keep Docker Desktop running** - Backend needs it
2. **Use logs** - `docker-compose logs -f` is your friend
3. **Restart when stuck** - `docker-compose restart backend` often fixes issues
4. **Check health endpoint** - Quick way to verify backend is working
5. **Frontend auto-reloads** - Code changes reflect immediately

---

## ⚠️ Important Notes

1. **API Key Security**: Don't commit backend/.env to Git (already in .gitignore)
2. **Port Conflicts**: Make sure ports 3000 and 8000 are free
3. **Docker Resources**: Backend needs ~3GB RAM, make sure Docker has enough
4. **First Build**: Takes 3-5 minutes, be patient
5. **Auto-reload**: Backend has uvicorn --reload, so code changes apply automatically

---

Good luck! 🍀
