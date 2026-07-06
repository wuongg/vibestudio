# 🖥️ Spec 07 — Frontend

**Stack:** Next.js 14 (App Router) · Tailwind · shadcn/ui · Monaco Editor · lucide-react
**Job:** A slick 3-panel UI that streams the multi-agent build in real time.

---

## Pages

### `/` (Home)
Hero + 3 example prompt cards + "Try it" button that opens `/studio?prompt=...`.

### `/studio`
The main workspace. 3 panels (like Cursor / v0).

---

## `/studio` layout

```
┌─────────────────────────────────────────────────────────────┐
│  VibeStudio 🎨                            [ History ] [ ⚙️ ]│
├──────────────┬─────────────────────┬────────────────────────┤
│              │                     │                        │
│  💬 Chat     │  🌀 Agent Stream    │  📄 Code Preview       │
│              │                     │                        │
│  [textarea]  │  ┌─Planner─┐        │  [Monaco Editor]       │
│  [Send ▶]    │  │working  │        │                        │
│              │  │Parsing  │        │  ┌─File tree──┐        │
│  History:    │  │intent...│        │  │ README.md  │        │
│  • Slack sum │  └─────────┘        │  │ agent.py   │        │
│  • Finance   │  ┌─Architect┐       │  │ tools.py   │        │
│              │  │working  │        │  └────────────┘        │
│              │  │Design 3 │        │                        │
│              │  │agents   │        │  [ ⬇ Download ZIP ]    │
│              │  └─────────┘        │  [ ☁ Deploy Cloud ]    │
│              │                     │                        │
└──────────────┴─────────────────────┴────────────────────────┘
```

---

## Key components

### `<AgentBubble />`
Displays one sub-agent's live status. Props: `name`, `status: "idle"|"working"|"done"|"error"`, `message`, `elapsed`. Uses a spinning icon while `working`, ✅ when done. Each sub-agent gets a distinct color (Planner=purple, Architect=blue, Coder=green, Critic=orange, Deployer=pink).

### `<CodeStream />`
Wraps Monaco Editor. On each `code_diff` event from SSE, apply the diff and briefly highlight the new lines.

### `<ChatInput />`
Textarea + send button. On send: POST `/api/build`, then open EventSource on `/api/stream/{session_id}`.

### `<FileTree />`
Simple tree of generated files. Click → loads into Monaco.

---

## SSE handling

```typescript
const source = new EventSource(`/api/stream/${sessionId}`);
source.addEventListener("agent_step", (e) => {
  const step = JSON.parse(e.data);
  updateAgentBubble(step.agent, step);
});
source.addEventListener("code_diff", (e) => {
  const { filename, diff } = JSON.parse(e.data);
  applyDiff(filename, diff);
});
source.addEventListener("complete", (e) => {
  const { download_url } = JSON.parse(e.data);
  setDownloadUrl(download_url);
  source.close();
});
```

---

## Design tokens (Tailwind)

```js
colors: {
  planner: "#a855f7",
  architect: "#3b82f6",
  coder: "#22c55e",
  critic: "#f97316",
  deployer: "#ec4899",
  bg: "#0a0a0a",
  panel: "#111111",
  border: "#262626",
}
```

Dark mode only. Use `Inter` font. Rounded corners `rounded-xl`. Subtle gradient background on the hero.

---

## Files to create

```
frontend/
├── package.json
├── next.config.js
├── tailwind.config.js
├── tsconfig.json
├── app/
│   ├── layout.tsx
│   ├── page.tsx                    ← home
│   ├── studio/
│   │   └── page.tsx                ← main workspace
│   └── globals.css
├── components/
│   ├── AgentBubble.tsx
│   ├── ChatInput.tsx
│   ├── CodeStream.tsx
│   ├── FileTree.tsx
│   ├── DownloadPanel.tsx
│   └── ui/                         ← shadcn/ui generated
├── lib/
│   ├── sse.ts                      ← EventSource wrapper
│   └── api.ts                      ← fetch helpers
└── public/
    └── logo.svg
```

---

## Home page copy (for `app/page.tsx`)

```
Headline:    Vibe code your own AI agents.
Subhead:     Describe what you want. VibeStudio builds, tests, and ships a
             multi-agent system for you. No boilerplate.

3 example prompts (clickable):
1. "Summarize my Gmail into a daily Slack standup"
2. "Categorize my expenses from a CSV and flag anomalies"
3. "Find and summarize the top 5 AI papers on arxiv this week"

CTA: [ Open Studio → ]
```
