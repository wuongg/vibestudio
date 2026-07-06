# 🎬 5-minute Demo Video Script

**Target length:** 4:30 – 4:55 (safe margin under the 5-min hard limit)
**Format:** screen capture + voiceover
**Recording tools:** OBS Studio or QuickTime, then ffmpeg trim

---

## 📋 Shot list

| Time | Scene | What's on screen | Voiceover |
|---|---|---|---|
| 0:00 – 0:15 | Title card | VibeStudio logo, tagline | *"What if you could vibe-code your own AI agents just by describing them? This is VibeStudio — a meta-agent that builds other agents, built for the Kaggle Vibe Coding Capstone."* |
| 0:15 – 0:45 | Problem framing | Split screen: 200-line ADK boilerplate vs a chat bubble | *"Building an ADK agent today means hundreds of lines of boilerplate. VibeStudio turns this into a single sentence."* |
| 0:45 – 1:00 | Home page | Cursor on `vibestudio.dev`, hover the 3 example cards | *"Pick a prompt, or write your own."* |
| 1:00 – 2:30 | **Live build #1: Gmail → Slack** | Type prompt in Studio, watch 5 sub-agents stream, code appears in Monaco | *"Planner extracts the intent. Architect designs a 3-agent pipeline. Coder writes the ADK project. Critic runs it in a sandbox — 4 checks, all green. Deploy zips it up. That took 12 seconds."* |
| 2:30 – 2:50 | Download & run | Terminal: `unzip`, `pip install -r requirements.txt`, `python main.py` — the generated agent responds | *"And it just runs."* |
| 2:50 – 3:20 | **Live build #2: Finance CSV** | Second prompt, faster montage | *"Different domain, different architecture. Same 12 seconds."* |
| 3:20 – 4:00 | **Security walkthrough** | Show `security/` folder, then paste a jailbreak prompt → gets blocked with a red banner | *"Because VibeStudio executes generated code, we built four defensive layers: a prompt guard, a resource-limited sandbox, an MCP allowlist, and a secret redactor. Try to jailbreak it — you get blocked."* |
| 4:00 – 4:30 | **Course concepts recap** | Overlay checklist: Multi-agent · MCP · Skills · Security · Spec-driven | *"Five course concepts, one product: multi-agent orchestration with ADK, a custom MCP server for the agent registry, three reusable skills, and defence in depth — all driven by natural-language specs."* |
| 4:30 – 4:55 | Outro | GitHub URL, "Try it →", credits | *"Vibe code your own agents at vibestudio.dev. Thanks for watching."* |

---

## 🎙️ Voiceover tips

- Speak at ~150 words/minute — the script above is timed for this pace.
- Record voice **separately** in a quiet room, then align in the editor.
- Add subtle background music (Freesound / royalty-free) at –18 dB.

## 🎨 On-screen text overlays

- `PlannerAgent → ArchitectAgent → CoderAgent → CriticAgent → DeployAgent` — animated sequence at 0:45
- Agent color pills matching the UI (planner=purple, architect=blue, coder=green, critic=orange, deployer=pink)
- Timer badge in the corner ticking during the live build

## 🎬 Editing checklist

- [ ] Cut all mouse hesitation (aim for 2× speed on filler)
- [ ] Highlight cursor with keystroke overlay when typing
- [ ] Zoom into the Monaco editor when code streams in
- [ ] Add a "boop" sound on each ✅
- [ ] Final render at 1080p60, YouTube upload as **Unlisted** (per Kaggle rules; a public link is required but not required to be indexed)
- [ ] Add captions (auto-generate on YouTube, then hand-edit the top ~30 corrections)

## 🎯 Judging hooks to hit

1. **"Wow"** — the meta angle. Say the word "meta-agent" at least twice.
2. **Course concepts** — mention *multi-agent*, *ADK*, *MCP*, *skills*, *security*, *spec-driven vibe coding* out loud.
3. **Real usefulness** — show the downloaded agent actually running.
4. **Solution design** — the security walkthrough is where the judges will pause.
