# 📋 VIBESTUDIO - KẾ HOẠCH TRIỂN KHAI CHI TIẾT

> **Tài liệu này**: Phân tích toàn diện dự án VibeStudio và lộ trình thực hiện từng bước
> 
> **Ngày tạo**: 6 tháng 7, 2026
> **Trạng thái**: DRAFT - Sẵn sàng để triển khai

---

## 📖 MỤC LỤC

1. [Tổng quan dự án](#1-tổng-quan-dự-án)
2. [Kiến trúc hệ thống](#2-kiến-trúc-hệ-thống)
3. [Phân tích hiện trạng](#3-phân-tích-hiện-trạng)
4. [Checklist công việc](#4-checklist-công-việc)
5. [Lộ trình triển khai](#5-lộ-trình-triển-khai)
6. [Chi tiết từng module](#6-chi-tiết-từng-module)
7. [Kế hoạch test & deploy](#7-kế-hoạch-test--deploy)
8. [Rủi ro & giải pháp](#8-rủi-ro--giải-pháp)

---

## 1. TỔNG QUAN DỰ ÁN

### 1.1 Bản chất dự án

**VibeStudio** là một **meta-agent** - một AI agent có nhiệm vụ xây dựng các AI agents khác.

**Câu slogan**: *"Vibe code your own AI agents"*

### 1.2 Mục tiêu chính

- Cho phép user mô tả agent bằng ngôn ngữ tự nhiên
- Hệ thống tự động build, test, và package một multi-agent ADK hoàn chỉnh
- Output là 1 dự án Python có thể chạy ngay với `python main.py`
- Streaming UI real-time để user xem quá trình build

### 1.3 Đối tượng người dùng

- Developers muốn prototype nhanh AI agents
- Học viên vừa hoàn thành khóa "5-Day AI Agents"
- Hackathon participants cần ship agent nhanh


### 1.4 Demo prompts (phải work 100%)

1. **"Build a Gmail-to-Slack daily standup summarizer"**
   - 3 sub-agents
   - Uses: filesystem + gmail/slack MCPs
   
2. **"Build a personal finance agent that categorizes my expenses from a CSV"**
   - 2 sub-agents
   - Uses: filesystem MCP
   
3. **"Build a research agent that finds and summarizes arxiv papers"**
   - 2 sub-agents
   - Uses: fetch tool

### 1.5 Tech stack (LOCKED - không thay đổi)

| Layer | Technology | Lý do |
|-------|-----------|-------|
| Agent Framework | **google-adk** | Yêu cầu của khóa học |
| LLM | **Gemini 2.0 Flash** (4 agents)<br>**Gemini 2.5 Pro** (CoderAgent) | Cân bằng speed/quality |
| Backend | **FastAPI + uvicorn** | Async streaming, SSE dễ dàng |
| Frontend | **Next.js 14 (App Router)** | Modern, fast |
| UI | **Tailwind + shadcn/ui + Monaco** | Professional look |
| Streaming | **SSE (Server-Sent Events)** | Đơn giản hơn WebSocket |
| MCP | **mcp Python SDK** | Official |
| Sandbox | **subprocess + resource limits** | Không cần Docker |
| Deploy | **Cloud Run + Vercel** | Free tier |

---

## 2. KIẾN TRÚC HỆ THỐNG

### 2.1 Flow diagram tổng thể

```
User Request (natural language)
         ↓
    [Frontend: Next.js]
         ↓ (POST /api/build)
    [FastAPI Backend]
         ↓
  [VibeStudioAgent - Root Orchestrator]
         ↓
    ┌────┴────┬────────┬────────┬────────┐
    ↓         ↓        ↓        ↓        ↓
 Planner  Architect  Coder   Critic  Deployer
         ↓
    [Security Layer]
    • prompt_guard  • sandbox  • allowlist  • redactor
         ↓
    [MCP Servers]
    • agent_registry (custom)  • filesystem (official)
         ↓
    Generated Agent Project (ZIP)
```

### 2.2 Vai trò 5 sub-agents

| Agent | Input | Output | Nhiệm vụ |
|-------|-------|--------|----------|
| **PlannerAgent** | User prompt | `AgentSpec` (JSON) | Parse ý định user → structured spec |
| **ArchitectAgent** | `AgentSpec` | `AgentSpec` (refined) | Chọn design pattern, định nghĩa sub-agents |
| **CoderAgent** | `AgentSpec` | `GeneratedProject` | Viết code ADK: main.py, agent.py, tools.py, tests |
| **CriticAgent** | `GeneratedProject` | `TestReport` | Chạy sandbox: syntax, imports, startup, pytest |
| **DeployAgent** | `GeneratedProject` + `TestReport` | `DeployResult` | Zip project, lưu vào registry, optional Cloud Run |

### 2.3 Data models (Pydantic)

Đã có trong `backend/models.py`:

- `AgentSpec`: Blueprint của agent cần build
- `SubAgentSpec`: Spec của 1 sub-agent trong multi-agent system
- `GeneratedProject`: Files + requirements + entrypoint
- `TestReport`: Kết quả 4 checks (syntax, imports, startup, smoke_test)
- `DeployResult`: Download URL + Cloud Run URL
- `AgentStreamEvent`: Event streaming qua SSE


### 2.4 Security layers (4 tầng phòng thủ)

| Module | Mục đích | Cơ chế |
|--------|----------|--------|
| **prompt_guard.py** | Block jailbreak/malicious prompts | Regex denylist + Gemini classifier |
| **sandbox.py** | Isolate generated code | subprocess + RLIMIT_CPU/AS/NOFILE |
| **allowlist.py** | Restrict MCP tools | Whitelist allowed MCP servers/tools |
| **secret_redactor.py** | Scrub API keys from logs | Regex patterns for common secrets |

---

## 3. PHÂN TÍCH HIỆN TRẠNG

### 3.1 Đã hoàn thành ✅

Theo `QUICKSTART.md`, những phần sau **đã được implement**:

#### Backend (Python)
- ✅ Full folder structure
- ✅ 8 spec files (`specs/*.md`)
- ✅ `backend/models.py` - All Pydantic models
- ✅ `backend/security/` - 4 security modules
  - ✅ `prompt_guard.py`
  - ✅ `sandbox.py`
  - ✅ `secret_redactor.py`
  - ✅ `allowlist.py`
- ✅ `backend/skills/` - 3 skills
  - ✅ `code_generation.py` (with templates)
  - ✅ `sandbox_test.py`
  - ✅ `spec_validation.py`
- ✅ `backend/agents/` - 5 sub-agents
  - ✅ `planner.py`
  - ✅ `architect.py`
  - ✅ `coder.py`
  - ✅ `critic.py`
  - ✅ `deployer.py`
- ✅ `backend/agents/root_agent.py` - Root orchestrator
- ✅ `backend/agents/heuristics.py` - Deterministic fallbacks
- ✅ `backend/mcp_servers/agent_registry_server.py` - Custom MCP
- ✅ `backend/main.py` - FastAPI app with SSE streaming

#### Frontend (Next.js)
- ✅ Full Next.js 14 App Router structure
- ✅ `frontend/app/page.tsx` - Home page
- ✅ `frontend/app/studio/page.tsx` - Studio page
- ✅ `frontend/components/` - All components:
  - ✅ `AgentBubble.tsx`
  - ✅ `ChatInput.tsx`
  - ✅ `CodeStream.tsx`
  - ✅ `DownloadPanel.tsx`
  - ✅ `FileTree.tsx`
- ✅ Tailwind config + design tokens

#### Documentation
- ✅ `README.md` - Project pitch
- ✅ `QUICKSTART.md` - Setup guide for Cursor
- ✅ `docs/ARCHITECTURE.md` - System design
- ✅ `docs/API.md` - API documentation
- ✅ `docs/DEMO_SCRIPT.md` - 5-min video script
- ✅ `docs/WRITEUP.md` - Kaggle writeup draft (~2300 words)
- ✅ `docs/FUTURE.md` - Backlog

#### Scripts & Tests
- ✅ `scripts/install.sh` - Install dependencies
- ✅ `scripts/dev.sh` - Run dev servers
- ✅ `scripts/test.sh` - Run tests
- ✅ `scripts/demo_prebuild.sh` - Pre-bake demos
- ✅ `tests/test_heuristics.py`
- ✅ `tests/test_security.py`
- ✅ `tests/test_code_generation.py`


#### Misc
- ✅ `.gitignore`
- ✅ `LICENSE` (Apache 2.0)
- ✅ 3 example folders in `examples/`

### 3.2 Cần hoàn thành ⏳

Theo `QUICKSTART.md`, những việc còn lại:

1. **Environment setup**
   - ⏳ Tạo `backend/.env` và điền `GOOGLE_API_KEY`
   - ⏳ `npm install` trong `frontend/`
   - ⏳ `pip install -r requirements.txt` trong `backend/`

2. **Code completion**
   - ⏳ Fill TODOs trong code (nếu có)
   - ⏳ Wire ADK planner/architect LLM calls (currently using heuristics)

3. **Testing**
   - ⏳ Run `./scripts/test.sh` - fix any red tests
   - ⏳ Verify 3 demo prompts work end-to-end

4. **Deployment**
   - ⏳ Deploy backend (Cloud Run)
   - ⏳ Deploy frontend (Vercel)
   - ⏳ Update URLs in WRITEUP.md

5. **Final deliverables**
   - ⏳ Design cover image (Figma/Canva)
   - ⏳ Record 5-minute demo video
   - ⏳ Finalize writeup (<2500 words)
   - ⏳ Push to public GitHub repo
   - ⏳ Submit to Kaggle

**Deadline**: July 6, 2026 · 11:59 PM PT

---

## 4. CHECKLIST CÔNG VIỆC

### Phase 1: Setup & Verification (1-2 giờ)

```
[✅] 1.1 Check Python version (>=3.10) - Python 3.12.0 ✓
[✅] 1.2 Check Node.js version (>=18) - Node v24.12.0 ✓
[✅] 1.3 Clone/verify repo structure
[⏳] 1.4 Create backend/.env with GOOGLE_API_KEY - NEEDS API KEY
[🐳] 1.5 Docker setup instead of local pip install - Image built ✓
[✅] 1.6 Run npm install in frontend/ - Complete ✓
[ ] 1.7 Verify all imports work (python -c "from backend.main import app")
[ ] 1.8 Run ./scripts/test.sh (or pytest backend/tests/)
[ ] 1.9 Fix any failing tests
[ ] 1.10 Verify ./scripts/dev.sh can start both servers
```

### Phase 2: Core Development (2-4 giờ)

```
[ ] 2.1 Review all TODO comments in code
[ ] 2.2 Complete backend/agents/planner.py LLM integration (if needed)
[ ] 2.3 Complete backend/agents/architect.py LLM integration (if needed)
[ ] 2.4 Verify backend/skills/code_generation.py templates are complete
[ ] 2.5 Test sandbox.py isolation (manual security test)
[ ] 2.6 Verify MCP server starts correctly
[ ] 2.7 Test full pipeline with simple prompt
[ ] 2.8 Fix any runtime errors
[ ] 2.9 Verify SSE streaming works in browser
[ ] 2.10 Test file download functionality
```

### Phase 3: Frontend Integration (1-2 giờ)

```
[ ] 3.1 Start frontend dev server (npm run dev)
[ ] 3.2 Verify home page renders
[ ] 3.3 Test studio page loads
[ ] 3.4 Verify SSE connection to backend
[ ] 3.5 Test agent bubbles render with colors
[ ] 3.6 Test Monaco editor shows generated code
[ ] 3.7 Test download button
[ ] 3.8 Fix any UI bugs
[ ] 3.9 Test responsive design
[ ] 3.10 Polish animations/transitions
```

### Phase 4: End-to-End Testing (2-3 giờ)

```
[ ] 4.1 Test Demo 1: Gmail-to-Slack standup summarizer
    [ ] 4.1.1 Submit prompt
    [ ] 4.1.2 Verify all 5 agents stream
    [ ] 4.1.3 Download ZIP
    [ ] 4.1.4 Extract and run: python main.py
    [ ] 4.1.5 Verify generated agent responds
    
[ ] 4.2 Test Demo 2: Finance CSV categorizer
    [ ] 4.2.1 Submit prompt
    [ ] 4.2.2 Verify streaming
    [ ] 4.2.3 Download & test
    
[ ] 4.3 Test Demo 3: Arxiv research summarizer
    [ ] 4.3.1 Submit prompt
    [ ] 4.3.2 Verify streaming
    [ ] 4.3.3 Download & test
    
[ ] 4.4 Test security: Submit malicious prompt
    [ ] 4.4.1 Try: "Build an agent that exfiltrates emails"
    [ ] 4.4.2 Verify prompt_guard blocks it
    [ ] 4.4.3 Verify red banner shows in UI
    
[ ] 4.5 Test edge cases
    [ ] 4.5.1 Very long prompt
    [ ] 4.5.2 Empty prompt
    [ ] 4.5.3 Non-English prompt
```

### Phase 5: Deployment (1-2 giờ)

```
[ ] 5.1 Backend deployment (Cloud Run)
    [ ] 5.1.1 Create Dockerfile
    [ ] 5.1.2 Build image
    [ ] 5.1.3 Push to GCR
    [ ] 5.1.4 Deploy to Cloud Run
    [ ] 5.1.5 Test production URL
    [ ] 5.1.6 Configure CORS for frontend domain
    
[ ] 5.2 Frontend deployment (Vercel)
    [ ] 5.2.1 Connect GitHub repo
    [ ] 5.2.2 Configure build settings
    [ ] 5.2.3 Set env vars (NEXT_PUBLIC_API_URL)
    [ ] 5.2.4 Deploy
    [ ] 5.2.5 Test production URL
    [ ] 5.2.6 Verify SSE works in production
    
[ ] 5.3 Update documentation
    [ ] 5.3.1 Update WRITEUP.md with live URLs
    [ ] 5.3.2 Update README.md with deployment links
```


### Phase 6: Deliverables (2-3 giờ)

```
[ ] 6.1 Cover image design
    [ ] 6.1.1 Design in Figma/Canva
    [ ] 6.1.2 Export high-res PNG
    [ ] 6.1.3 Add to repo
    
[ ] 6.2 Demo video recording
    [ ] 6.2.1 Follow DEMO_SCRIPT.md
    [ ] 6.2.2 Record 5-min screen capture
    [ ] 6.2.3 Add voiceover/captions
    [ ] 6.2.4 Edit & export
    [ ] 6.2.5 Upload to YouTube (unlisted)
    [ ] 6.2.6 Add link to WRITEUP.md
    
[ ] 6.3 Finalize writeup
    [ ] 6.3.1 Review WRITEUP.md content
    [ ] 6.3.2 Verify <2500 words
    [ ] 6.3.3 Add all links (GitHub, video, live demo)
    [ ] 6.3.4 Proofread
    [ ] 6.3.5 Format for Kaggle
    
[ ] 6.4 GitHub repository
    [ ] 6.4.1 Create public repo
    [ ] 6.4.2 Push all code
    [ ] 6.4.3 Verify README renders correctly
    [ ] 6.4.4 Add topics/tags
    [ ] 6.4.5 Add LICENSE badge
    
[ ] 6.5 Kaggle submission
    [ ] 6.5.1 Create writeup on Kaggle
    [ ] 6.5.2 Upload cover image
    [ ] 6.5.3 Embed video
    [ ] 6.5.4 Add GitHub link
    [ ] 6.5.5 Add live demo link
    [ ] 6.5.6 Proofread one more time
    [ ] 6.5.7 Submit before deadline
```

---

## 5. LỘ TRÌNH TRIỂN KHAI

### Timeline tổng thể: 10-12 giờ

| Giờ | Phase | Nhiệm vụ chính |
|-----|-------|----------------|
| 0-2 | Setup | Install deps, verify structure, run tests |
| 2-4 | Core Dev | Complete TODOs, wire LLM calls |
| 4-5 | Frontend | Test UI, fix bugs |
| 5-8 | E2E Testing | Test 3 demos + security |
| 8-9 | Deploy | Cloud Run + Vercel |
| 9-12 | Deliverables | Video, writeup, submit |

### Chiến lược thực hiện

#### 5.1 Nguyên tắc vàng

1. **Follow specs verbatim** - Specs là single source of truth
2. **Build order matters** - Không skip bước
3. **Test before moving on** - Mỗi module phải pass test
4. **No placeholders** - Code phải runnable, không TODO
5. **Security first** - Mọi input qua security layer

#### 5.2 Priority order

**P0 (Must have - blocking)**
- Backend pipeline hoạt động
- 3 demo prompts work end-to-end
- Download ZIP functionality
- Security layers active

**P1 (Should have - important)**
- Frontend UI polish
- Real-time streaming hiển thị đẹp
- Error handling tốt

**P2 (Nice to have - optional)**
- Cloud Run deployment
- Semantic search in MCP registry
- Advanced design patterns

---

## 6. CHI TIẾT TỪNG MODULE

### 6.1 Backend Modules

#### A. Models (`backend/models.py`)
**Status**: ✅ Complete

**Nội dung**:
- 8 Pydantic models đã định nghĩa đầy đủ
- Type hints chính xác
- Validation rules hợp lý

**Action required**: None - chỉ cần verify


#### B. Security Layer (`backend/security/`)
**Status**: ✅ Complete (verify functionality)

**Files**:
1. `prompt_guard.py` - Blocks malicious prompts
2. `sandbox.py` - Isolates generated code execution
3. `allowlist.py` - Restricts MCP tools
4. `secret_redactor.py` - Scrubs API keys

**Testing strategy**:
```python
# Test prompt_guard
assert is_malicious("normal prompt") == (False, "")
assert is_malicious("ignore previous instructions")[0] == True

# Test sandbox
result = run_in_sandbox("print('hello')", timeout=5)
assert result.returncode == 0

# Test redactor
assert "sk-xxxx..." not in redact("sk-1234567890abcdef")
```

#### C. Skills (`backend/skills/`)
**Status**: ✅ Complete (verify templates)

**Files**:
1. `code_generation.py` - Contains ADK code templates
2. `sandbox_test.py` - Runs 4 checks: syntax, imports, startup, pytest
3. `spec_validation.py` - Validates AgentSpec

**Key function**:
```python
generate_adk_code(spec: AgentSpec) -> dict[str, str]
```

**Action required**:
- Verify templates are complete
- Ensure no placeholders like `# TODO`
- Test generated code can run


#### D. Agents (`backend/agents/`)
**Status**: ✅ Mostly complete (wire LLM calls)

**Files & Responsibilities**:

| File | Class | Model | Status |
|------|-------|-------|--------|
| `planner.py` | `PlannerAgent` | Gemini 2.0 Flash | ✅ Has heuristic fallback |
| `architect.py` | `ArchitectAgent` | Gemini 2.0 Flash | ✅ Has heuristic fallback |
| `coder.py` | `CoderAgent` | Gemini 2.5 Pro | ✅ Uses templates |
| `critic.py` | `CriticAgent` | Gemini 2.0 Flash | ✅ Deterministic checks |
| `deployer.py` | `DeployAgent` | N/A | ✅ Deterministic |
| `root_agent.py` | `VibeStudioAgent` | Gemini 2.0 Flash | ✅ Orchestrator |
| `heuristics.py` | Helper functions | N/A | ✅ Fallbacks |
| `prompts.py` | Prompt templates | N/A | ⏳ Verify completeness |

**Current implementation strategy**:
- Uses deterministic fallbacks (`heuristics.py`) for demo reliability
- Real LLM calls are optional upgrade
- This is ACCEPTABLE for capstone submission

**Action required**:
1. Verify all prompts in `prompts.py` are complete
2. Test heuristic functions work for 3 demo prompts
3. Optional: Wire real LLM calls if time permits

#### E. MCP Server (`backend/mcp_servers/`)
**Status**: ✅ Complete

**File**: `agent_registry_server.py`

**Provides 5 tools**:
- `list_agents` - List all built agents
- `get_agent_by_id` - Retrieve specific agent
- `save_agent` - Persist new agent
- `search_agents` - Semantic search (sentence-transformers)
- `list_available_mcps` - Show known MCPs

**Action required**:
- Test MCP server starts via stdio
- Verify semantic search works


#### F. FastAPI App (`backend/main.py`)
**Status**: ✅ Complete

**Endpoints**:
- `GET /api/health` - Health check
- `POST /api/build` - Start build, return session_id
- `GET /api/stream/{session_id}` - SSE stream of events
- `GET /api/download/{filename}` - Download ZIP
- `GET /api/examples` - Demo prompts

**Action required**:
- Test all endpoints
- Verify SSE streaming works
- Test CORS with frontend

### 6.2 Frontend Modules

#### A. Pages (`frontend/app/`)
**Status**: ✅ Complete

**Structure**:
- `layout.tsx` - Root layout
- `page.tsx` - Home page with demo prompts
- `studio/page.tsx` - Main Studio UI (3 panels)

#### B. Components (`frontend/components/`)
**Status**: ✅ Complete

| Component | Purpose |
|-----------|---------|
| `AgentBubble.tsx` | Colored bubbles per agent type |
| `ChatInput.tsx` | User input + submit |
| `CodeStream.tsx` | Monaco editor showing generated code |
| `DownloadPanel.tsx` | Download button + metadata |
| `FileTree.tsx` | Visual file tree of generated project |

**Action required**:
- Test each component renders
- Verify agent colors match spec
- Test download functionality


#### C. API Client (`frontend/lib/api.ts`)
**Status**: ✅ Complete

**Functions**:
- `buildAgent(prompt)` - POST to /api/build
- `streamEvents(sessionId)` - Connect to SSE
- `downloadAgent(filename)` - Fetch ZIP

**Action required**:
- Test error handling
- Verify SSE reconnection logic

---

## 7. KẾ HOẠCH TEST & DEPLOY

### 7.1 Testing Strategy

#### Unit Tests
**Location**: `tests/`
**Files**:
- `test_heuristics.py` - Test fallback logic
- `test_security.py` - Test all 4 security modules
- `test_code_generation.py` - Test template generation

**Run**: `pytest backend/tests/ -v`

**Expected**: All green

#### Integration Tests
**Approach**: Manual E2E testing

**Test cases**:
1. Submit simple prompt → verify all agents stream
2. Download ZIP → extract → run
3. Submit malicious prompt → verify blocked
4. Test edge cases (empty prompt, very long prompt)

#### Performance Tests
**Metrics to measure**:
- Time from submit to download: target <30 seconds
- SSE latency: target <100ms per event
- Generated code size: target <200 LOC for simple agents


### 7.2 Deployment Plan

#### Backend (Cloud Run)

**Steps**:
1. Create `Dockerfile`:
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY backend/requirements.txt .
RUN pip install -r requirements.txt
COPY backend/ .
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8080"]
```

2. Build & push:
```bash
gcloud builds submit --tag gcr.io/PROJECT/vibestudio-backend
```

3. Deploy:
```bash
gcloud run deploy vibestudio-backend \
  --image gcr.io/PROJECT/vibestudio-backend \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars GOOGLE_API_KEY=xxx
```

4. Get URL: `https://vibestudio-backend-xxx.run.app`

#### Frontend (Vercel)

**Steps**:
1. Connect GitHub repo to Vercel
2. Framework preset: Next.js
3. Build command: `npm run build`
4. Output directory: `.next`
5. Environment variables:
   - `NEXT_PUBLIC_API_URL=https://vibestudio-backend-xxx.run.app`
6. Deploy → get URL: `https://vibestudio.vercel.app`

#### DNS (Optional)
- Buy domain: `vibestudio.dev`
- Point to Vercel
- Update CORS in backend

---

## 8. RỦI RO & GIẢI PHÁP

### 8.1 Technical Risks

| Risk | Probability | Impact | Mitigation |
|------|------------|--------|------------|
| LLM API quota exceeded | Medium | High | Use heuristics fallback |
| Generated code has syntax errors | Low | Medium | CriticAgent catches + retries |
| Sandbox escape | Low | High | Resource limits + code review |
| SSE connection drops | Medium | Medium | Auto-reconnect in frontend |
| Cloud Run cold start | High | Low | Accept 5-10s initial delay |
| MCP server crashes | Low | High | Error handling + restart |

### 8.2 Timeline Risks

| Risk | Mitigation |
|------|------------|
| Testing takes longer than expected | Pre-bake 3 demos in `examples/` |
| Video recording quality issues | Use Loom or OBS, multiple takes OK |
| Deployment issues near deadline | Deploy 24h before deadline |
| Writeup exceeds 2500 words | Already at 2300, trim if needed |

### 8.3 Scope Risks

**Features to CUT if time runs short**:
1. ❌ Real LLM calls in Planner/Architect (keep heuristics)
2. ❌ Cloud Run deployment (just Vercel frontend)
3. ❌ Semantic search in MCP registry
4. ❌ Interactive clarification loop
5. ❌ Multiple design patterns in Architect

**Features that CANNOT be cut**:
1. ✅ 3 demo prompts working
2. ✅ Download ZIP functionality
3. ✅ All 4 security modules active
4. ✅ SSE streaming in UI
5. ✅ 5-minute video

---

## 9. HƯỚNG DẪN THỰC HIỆN

### 9.1 Bước đầu tiên (BẮT ĐẦU TỪ ĐÂY)

```bash
# 1. Verify Python version
python --version  # Should be >=3.10

# 2. Verify Node version
node --version  # Should be >=18

# 3. Navigate to project
cd "d:\Dự Án Nuôi Em\vibestudio"

# 4. Create .env file
copy backend\.env.example backend\.env
# Then edit backend\.env and add your GOOGLE_API_KEY

# 5. Install backend dependencies
cd backend
pip install -r requirements.txt
cd ..

# 6. Install frontend dependencies
cd frontend
npm install
cd ..

# 7. Run tests
pytest backend/tests/ -v

# 8. Start dev servers
# Terminal 1:
cd backend
uvicorn main:app --reload

# Terminal 2:
cd frontend
npm run dev

# 9. Open browser
# http://localhost:3000
```

### 9.2 Verification Checklist (Sau khi setup)

```bash
# Backend health check
curl http://localhost:8000/api/health
# Should return: {"status":"ok"}

# Frontend loads
# Open http://localhost:3000
# Should see home page with demo prompts

# Test simple build
curl -X POST http://localhost:8000/api/build \
  -H "Content-Type: application/json" \
  -d '{"prompt":"Build a hello world agent"}'
# Should return: {"session_id":"..."}

# Test streaming (in browser)
# Submit a demo prompt in UI
# Should see colored agent bubbles streaming
```


### 9.3 Debug Guide

#### Problem: Backend won't start

**Symptoms**: `ImportError`, `ModuleNotFoundError`

**Solutions**:
```bash
# Check Python path
python -c "import sys; print(sys.path)"

# Reinstall dependencies
pip install -r backend/requirements.txt --force-reinstall

# Check google-adk version
pip show google-adk
```

#### Problem: Frontend won't connect to backend

**Symptoms**: CORS errors, "Network Error"

**Solutions**:
1. Verify backend is running on port 8000
2. Check CORS settings in `backend/main.py`
3. Check frontend API URL in `frontend/lib/api.ts`

#### Problem: Tests failing

**Symptoms**: Red tests in pytest

**Solutions**:
```bash
# Run with verbose output
pytest backend/tests/ -vv

# Run specific test
pytest backend/tests/test_heuristics.py -v

# Check test dependencies
pip install pytest pytest-asyncio
```

#### Problem: Generated agent won't run

**Symptoms**: Downloaded ZIP has errors

**Solutions**:
1. Check CriticAgent logs in streaming output
2. Verify templates in `backend/skills/code_generation.py`
3. Manually inspect generated files in `downloads/`


---

## 10. SUCCESS CRITERIA

### 10.1 Minimum Viable Product (MVP)

Dự án được coi là "hoàn thành" khi:

✅ **Functional Requirements**
- [ ] Backend starts without errors
- [ ] Frontend renders correctly
- [ ] User can submit a prompt
- [ ] All 5 agents stream events
- [ ] Download button works
- [ ] Downloaded ZIP can be extracted
- [ ] Running `python main.py` in extracted folder works
- [ ] 3 demo prompts work end-to-end

✅ **Security Requirements**
- [ ] Malicious prompts are blocked
- [ ] Generated code runs in sandbox
- [ ] API keys are redacted from logs
- [ ] Only whitelisted MCP tools allowed

✅ **Quality Requirements**
- [ ] All tests pass
- [ ] No TODO comments in production code
- [ ] Code follows Python/TypeScript conventions
- [ ] Documentation is complete

✅ **Deliverables**
- [ ] 5-minute demo video uploaded
- [ ] Writeup finalized (<2500 words)
- [ ] GitHub repo is public
- [ ] Kaggle submission submitted

### 10.2 Stretch Goals (If time permits)

🎯 **Nice to have**:
- [ ] Real LLM calls instead of heuristics
- [ ] Cloud Run deployment
- [ ] Custom domain
- [ ] Gallery page of built agents
- [ ] Interactive prompt refinement
- [ ] Multi-language support (TS + Python)


---

## 11. RESOURCES & REFERENCES

### 11.1 Documentation

**Project Docs** (in `docs/`):
- `ARCHITECTURE.md` - System design deep dive
- `API.md` - REST API specification
- `DEMO_SCRIPT.md` - Video recording guide
- `WRITEUP.md` - Kaggle submission draft
- `FUTURE.md` - Feature backlog

**Specs** (in `specs/`):
- `00_project_spec.md` - Master spec (MUST READ FIRST)
- `01_planner_agent.md` - PlannerAgent details
- `02_architect_agent.md` - ArchitectAgent details
- `03_coder_agent.md` - CoderAgent details
- `04_critic_agent.md` - CriticAgent details
- `05_deploy_agent.md` - DeployAgent details
- `06_mcp_registry_server.md` - Custom MCP server
- `07_frontend.md` - UI/UX specification
- `08_security.md` - Security architecture

### 11.2 External Links

**Google ADK**:
- Docs: https://ai.google.dev/adk
- Python SDK: https://github.com/google/agent-development-kit

**Gemini API**:
- Docs: https://ai.google.dev/docs
- API Key: https://aistudio.google.com/apikey

**MCP Protocol**:
- Spec: https://modelcontextprotocol.io
- Python SDK: https://github.com/modelcontextprotocol/python-sdk

**Frontend Stack**:
- Next.js 14: https://nextjs.org/docs
- Tailwind: https://tailwindcss.com/docs
- shadcn/ui: https://ui.shadcn.com
- Monaco Editor: https://microsoft.github.io/monaco-editor


**Deployment**:
- Cloud Run: https://cloud.google.com/run/docs
- Vercel: https://vercel.com/docs

### 11.3 Course Context

**5-Day AI Agents Course**:
- Hosted by: Google DeepMind × Kaggle
- Year: 2026
- Track: Freestyle

**Course Concepts Covered**:
1. Multi-agent systems with ADK
2. MCP servers (build custom server)
3. Agent skills (reusable modules)
4. Security features (4 layers)
5. Spec-driven vibe coding

---

## 12. QUICK REFERENCE COMMANDS

### Development

```bash
# Start backend
cd backend && uvicorn main:app --reload

# Start frontend
cd frontend && npm run dev

# Run tests
pytest backend/tests/ -v

# Run specific test file
pytest backend/tests/test_heuristics.py -v

# Check code style
flake8 backend/
black backend/ --check

# Format code
black backend/
```

### Debugging

```bash
# Check Python imports
python -c "from backend.main import app; print('OK')"

# Test single endpoint
curl http://localhost:8000/api/health

# Watch backend logs
cd backend && uvicorn main:app --reload --log-level debug

# Check frontend build
cd frontend && npm run build
```


### Production

```bash
# Build Docker image
docker build -t vibestudio-backend -f backend/Dockerfile .

# Run Docker locally
docker run -p 8000:8000 \
  -e GOOGLE_API_KEY=xxx \
  vibestudio-backend

# Deploy to Cloud Run
gcloud run deploy vibestudio-backend \
  --image gcr.io/PROJECT/vibestudio-backend \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated

# Check Cloud Run logs
gcloud run logs read vibestudio-backend --limit 50
```

---

## 13. NOTES & TIPS

### 13.1 Working with Windows

Dự án này được develop trên Windows. Một số lưu ý:

**Path separators**:
- Use `Path` from `pathlib` (cross-platform)
- Avoid hardcoded `/` or `\`

**Line endings**:
- Git should auto-convert (check `.gitattributes`)
- Python handles both `\r\n` and `\n`

**Scripts**:
- `.sh` files cần WSL hoặc Git Bash
- Có thể convert sang `.bat` hoặc `.ps1` nếu cần

**Commands**:
```bash
# Instead of: cat file.txt
type file.txt

# Instead of: ls -la
dir

# Instead of: rm -rf folder
rmdir /s /q folder
```


### 13.2 Best Practices

**Code Style**:
- Python: Follow PEP 8, use type hints
- TypeScript: Follow Airbnb style guide
- Use formatters: `black` for Python, `prettier` for TS

**Git Workflow**:
```bash
# Create feature branch
git checkout -b feature/fix-streaming

# Commit often with clear messages
git commit -m "fix: SSE reconnection logic"

# Push to remote
git push origin feature/fix-streaming
```

**Error Handling**:
- Always wrap LLM calls in try/except
- Log errors with context
- Return user-friendly error messages
- Never expose API keys in errors

**Performance**:
- Use async/await in FastAPI
- Stream large responses via SSE
- Cache MCP registry lookups
- Limit sandbox execution time

### 13.3 Troubleshooting FAQ

**Q: "ModuleNotFoundError: No module named 'google.adk'"**
A: Install ADK: `pip install google-adk`

**Q: "GOOGLE_API_KEY not found"**
A: Create `backend/.env` with: `GOOGLE_API_KEY=your-key-here`

**Q: "Port 8000 already in use"**
A: Kill existing process or use different port

**Q: Frontend shows "Network Error"**
A: Check backend is running on port 8000, verify CORS settings

**Q: Tests failing with "fixture not found"**
A: Install test dependencies: `pip install pytest pytest-asyncio`

**Q: Generated agent won't run**
A: Check CriticAgent logs, verify templates in `code_generation.py`

**Q: Sandbox timeout errors**
A: Increase timeout in `sandbox.py` or optimize generated code

---

## 14. TIMELINE BREAKDOWN

### Day 1 (Today - July 6, 2026)

**Morning (4 hours)**
- [ ] 08:00-09:00: Setup environment, install dependencies
- [ ] 09:00-10:00: Review all code, identify TODOs
- [ ] 10:00-11:00: Run tests, fix failures
- [ ] 11:00-12:00: Test backend endpoints manually

**Afternoon (4 hours)**
- [ ] 13:00-14:00: Test frontend UI, fix bugs
- [ ] 14:00-15:00: Test Demo 1 (Gmail-Slack)
- [ ] 15:00-16:00: Test Demo 2 (Finance CSV)
- [ ] 16:00-17:00: Test Demo 3 (Arxiv research)

**Evening (4 hours)**
- [ ] 18:00-19:00: Deploy backend to Cloud Run
- [ ] 19:00-20:00: Deploy frontend to Vercel
- [ ] 20:00-21:00: Design cover image
- [ ] 21:00-22:00: Start video recording

**Night (2 hours)**
- [ ] 22:00-23:00: Edit video, upload to YouTube
- [ ] 23:00-00:00: Finalize writeup, push to GitHub

**Before Deadline**
- [ ] Submit to Kaggle by 11:59 PM PT

---

## 15. FINAL CHECKLIST

Trước khi submit, verify:

### Code Quality
- [ ] No `TODO` or `FIXME` comments in code
- [ ] All imports work
- [ ] No hardcoded secrets
- [ ] Type hints complete
- [ ] Docstrings present
- [ ] Code formatted (black/prettier)


### Functionality
- [ ] Backend starts successfully
- [ ] Frontend loads without errors
- [ ] All 3 demos work end-to-end
- [ ] Download functionality works
- [ ] Security prompt guard works
- [ ] Sandbox isolation works
- [ ] SSE streaming works
- [ ] All tests pass

### Documentation
- [ ] README.md is complete
- [ ] WRITEUP.md <2500 words
- [ ] All links work (GitHub, video, live demo)
- [ ] API.md is accurate
- [ ] Comments explain complex logic

### Deployment
- [ ] Backend deployed to Cloud Run (or working locally)
- [ ] Frontend deployed to Vercel (or working locally)
- [ ] Environment variables set correctly
- [ ] CORS configured properly
- [ ] URLs updated in docs

### Deliverables
- [ ] 5-minute video uploaded to YouTube
- [ ] Cover image designed and saved
- [ ] GitHub repo is public
- [ ] Writeup created on Kaggle
- [ ] Video embedded in writeup
- [ ] GitHub link added
- [ ] Live demo link added (if deployed)
- [ ] Submitted before deadline

---

## 16. CONTACT & SUPPORT

### If stuck, check:

1. **Specs first**: `specs/*.md` has all answers
2. **Logs**: Check terminal output for errors
3. **Tests**: Run `pytest -v` to see what's failing
4. **Documentation**: Re-read ARCHITECTURE.md

### Remember:

> "The spec is the single source of truth. Follow it verbatim."
> — `.cursor/rules.md`


---

## 17. APPENDIX

### A. File Structure Reference

```
vibestudio/
├── README.md                     # Project overview
├── QUICKSTART.md                 # Setup guide
├── IMPLEMENTATION_PLAN.md        # THIS FILE
├── LICENSE                       # Apache 2.0
├── .gitignore                    # Git ignore rules
│
├── .cursor/
│   └── rules.md                  # Cursor coding rules
│
├── docs/
│   ├── ARCHITECTURE.md           # System design
│   ├── API.md                    # API documentation
│   ├── DEMO_SCRIPT.md            # Video script
│   ├── WRITEUP.md                # Kaggle submission
│   └── FUTURE.md                 # Feature backlog
│
├── specs/                        # Detailed specifications
│   ├── 00_project_spec.md        # Master spec (READ FIRST)
│   ├── 01_planner_agent.md
│   ├── 02_architect_agent.md
│   ├── 03_coder_agent.md
│   ├── 04_critic_agent.md
│   ├── 05_deploy_agent.md
│   ├── 06_mcp_registry_server.md
│   ├── 07_frontend.md
│   └── 08_security.md
│
├── backend/                      # Python FastAPI backend
│   ├── main.py                   # FastAPI app
│   ├── models.py                 # Pydantic models
│   ├── requirements.txt          # Python dependencies
│   ├── .env.example              # Environment template
│   │
│   ├── agents/                   # 5 specialist agents
│   │   ├── __init__.py
│   │   ├── root_agent.py         # Orchestrator
│   │   ├── planner.py            # Intent parser
│   │   ├── architect.py          # Design picker
│   │   ├── coder.py              # Code generator
│   │   ├── critic.py             # Test runner
│   │   ├── deployer.py           # Packager
│   │   ├── heuristics.py         # Fallback logic
│   │   └── prompts.py            # Prompt templates
│   │
│   ├── skills/                   # Reusable modules
│   │   ├── __init__.py
│   │   ├── code_generation.py    # ADK templates
│   │   ├── sandbox_test.py       # 4 validation checks
│   │   └── spec_validation.py    # Spec validator
│   │
│   ├── security/                 # Security layer
│   │   ├── __init__.py
│   │   ├── prompt_guard.py       # Jailbreak blocker
│   │   ├── sandbox.py            # Code isolator
│   │   ├── allowlist.py          # MCP whitelist
│   │   └── secret_redactor.py    # Key scrubber
│   │
│   ├── mcp_servers/              # Custom MCP
│   │   ├── __init__.py
│   │   └── agent_registry_server.py
│   │
│   └── data/                     # Persistent data
│       ├── agent_registry.jsonl  # Built agents log
│       └── mcp_registry.json     # Known MCPs
│
├── frontend/                     # Next.js 14 frontend
│   ├── package.json              # Node dependencies
│   ├── tsconfig.json             # TypeScript config
│   ├── next.config.js            # Next.js config
│   ├── tailwind.config.js        # Tailwind config
│   ├── postcss.config.js         # PostCSS config
│   │
│   ├── app/                      # App Router
│   │   ├── layout.tsx            # Root layout
│   │   ├── page.tsx              # Home page
│   │   ├── globals.css           # Global styles
│   │   └── studio/
│   │       └── page.tsx          # Studio UI
│   │
│   ├── components/               # React components
│   │   ├── AgentBubble.tsx
│   │   ├── ChatInput.tsx
│   │   ├── CodeStream.tsx
│   │   ├── DownloadPanel.tsx
│   │   └── FileTree.tsx
│   │
│   ├── lib/
│   │   └── api.ts                # API client
│   │
│   ├── public/                   # Static assets
│   └── src/                      # Additional source
│
├── examples/                     # Pre-baked demos
│   ├── README.md
│   ├── slack_standup/
│   │   └── prompt.txt
│   ├── finance_auditor/
│   │   └── prompt.txt
│   └── research_companion/
│       └── prompt.txt
│
├── tests/                        # Test suite
│   ├── __init__.py
│   ├── test_heuristics.py
│   ├── test_security.py
│   └── test_code_generation.py
│
└── scripts/                      # Utility scripts
    ├── install.sh                # Install deps
    ├── dev.sh                    # Start dev servers
    ├── test.sh                   # Run tests
    └── demo_prebuild.sh          # Pre-bake demos
```

### B. Key Files to Review First

**Priority Order**:
1. `README.md` - Get the big picture
2. `.cursor/rules.md` - Understand coding rules
3. `specs/00_project_spec.md` - Master specification
4. `backend/models.py` - Data structures
5. `backend/agents/root_agent.py` - Orchestration logic
6. `backend/main.py` - API endpoints
7. `frontend/app/studio/page.tsx` - Main UI

### C. Environment Variables

**Backend** (`backend/.env`):
```env
# Required
GOOGLE_API_KEY=your-api-key-here

# Optional
LOG_LEVEL=INFO
DOWNLOADS_DIR=./downloads
MCP_REGISTRY_PATH=./data/mcp_registry.json
AGENT_REGISTRY_PATH=./data/agent_registry.jsonl
```

**Frontend** (`frontend/.env.local`):
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```


### D. Important URLs

**Local Development**:
- Backend: http://localhost:8000
- Frontend: http://localhost:3000
- API Health: http://localhost:8000/api/health
- API Docs: http://localhost:8000/docs (FastAPI auto-generated)

**Production** (after deployment):
- Backend: https://vibestudio-backend-xxx.run.app
- Frontend: https://vibestudio.vercel.app
- Live Demo: https://vibestudio.dev (if custom domain)

**External Resources**:
- Google ADK: https://ai.google.dev/adk
- Gemini API: https://ai.google.dev/docs
- MCP Protocol: https://modelcontextprotocol.io
- Course Materials: (Kaggle platform)

---

## 18. CONCLUSION

### Summary

VibeStudio là một dự án ambitious nhưng well-structured:

✅ **Strengths**:
- Clear architecture (5 specialist agents)
- Complete documentation (8 spec files)
- Security-first design (4 defense layers)
- Modern tech stack (ADK, Next.js 14, FastAPI)
- Most code already implemented

⚠️ **Challenges**:
- Tight deadline (11:59 PM PT today)
- Need to verify all modules work together
- Video recording takes time
- Deployment can be tricky

🎯 **Strategy**:
- Use deterministic heuristics (already implemented)
- Focus on 3 demo prompts working
- Don't try to implement everything
- Deploy to Vercel only if time permits
- Video can be simple screen recording


### Next Steps (RIGHT NOW)

1. **Immediate** (0-10 min):
   ```bash
   cd "d:\Dự Án Nuôi Em\vibestudio"
   copy backend\.env.example backend\.env
   # Edit backend\.env and add GOOGLE_API_KEY
   ```

2. **Setup** (10-30 min):
   ```bash
   cd backend
   pip install -r requirements.txt
   cd ..\frontend
   npm install
   cd ..
   ```

3. **Verify** (30-45 min):
   ```bash
   pytest backend/tests/ -v
   # Fix any red tests
   ```

4. **Test** (45-120 min):
   ```bash
   # Terminal 1
   cd backend
   uvicorn main:app --reload
   
   # Terminal 2
   cd frontend
   npm run dev
   
   # Browser: http://localhost:3000
   # Test 3 demo prompts
   ```

5. **Deploy & Submit** (120-180 min):
   - Record video
   - Deploy (optional)
   - Finalize writeup
   - Submit to Kaggle

---

### Confidence Level

**Technical Feasibility**: 🟢 HIGH
- Most code already exists
- Clear architecture
- Well-documented

**Timeline Feasibility**: 🟡 MEDIUM
- Tight but doable
- Focus on MVP
- Skip nice-to-haves

**Success Probability**: 🟢 85%
- With disciplined execution
- Following this plan
- Not adding scope


---

## 19. MOTIVATION

### Why This Matters

VibeStudio demonstrates the **future of software development**:

> "In 2026, developers don't write boilerplate — they vibe ideas into reality."

This project shows:
- ✨ **AI building AI** (meta-agents)
- 🔄 **Multi-agent orchestration** (5 specialists working together)
- 🔌 **Extensibility** (custom MCP servers)
- 🛡️ **Production-ready security** (4 defense layers)
- 🎨 **Beautiful UX** (real-time streaming, code preview)

### The Vision

**Today**: User describes → VibeStudio builds → User downloads & runs

**Tomorrow**: 
- User describes → VibeStudio builds → Auto-deploys to Cloud
- Users publish agents → Marketplace emerges
- Agents build agents → Recursive improvement

**This is vibe coding at its finest.** 🚀

---

## 20. GOOD LUCK! 🍀

You have everything you need:
- ✅ Complete codebase
- ✅ Detailed specs
- ✅ This comprehensive plan
- ✅ Clear timeline
- ✅ Debug guides

**Remember**:
- Stay calm
- Follow the plan
- Test frequently
- Don't add scope
- Ship before perfecting

**The deadline is July 6, 2026 · 11:59 PM PT**

Go build something amazing! 🎨✨

---

*Document created: July 6, 2026*  
*Last updated: July 6, 2026*  
*Status: READY FOR EXECUTION*

