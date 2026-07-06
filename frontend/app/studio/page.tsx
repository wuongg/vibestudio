"use client";
import { Suspense, useEffect, useMemo, useRef, useState } from "react";
import { useSearchParams } from "next/navigation";
import AgentBubble, { AgentStatus } from "@/components/AgentBubble";
import ChatInput from "@/components/ChatInput";
import CodeStream from "@/components/CodeStream";
import FileTree from "@/components/FileTree";
import DownloadPanel from "@/components/DownloadPanel";
import { Sparkles } from "lucide-react";

type StreamEvent = {
  agent: "PlannerAgent"|"ArchitectAgent"|"CoderAgent"|"CriticAgent"|"DeployAgent"|"RootAgent";
  status: AgentStatus;
  message: string;
  payload?: any;
  timestamp?: string;
};

const AGENTS: StreamEvent["agent"][] = ["PlannerAgent", "ArchitectAgent", "CoderAgent", "CriticAgent", "DeployAgent"];

function StudioLoading() {
  return (
    <div className="min-h-screen flex items-center justify-center text-neutral-500">
      Loading studio…
    </div>
  );
}

function StudioContent() {
  const searchParams = useSearchParams();
  const initialPrompt = searchParams.get("prompt") ?? "";
  const [prompt, setPrompt] = useState(initialPrompt);
  const [events, setEvents] = useState<StreamEvent[]>([]);
  const [files, setFiles] = useState<Record<string, string>>({});
  const [selected, setSelected] = useState<string | null>(null);
  const [downloadUrl, setDownloadUrl] = useState<string | null>(null);
  const [running, setRunning] = useState(false);
  const esRef = useRef<EventSource | null>(null);

  const perAgentLatest = useMemo(() => {
    const map: Record<string, StreamEvent | undefined> = {};
    for (const ev of events) map[ev.agent] = ev;
    return map;
  }, [events]);

  async function submit() {
    if (!prompt.trim() || running) return;
    setEvents([]); setFiles({}); setSelected(null); setDownloadUrl(null); setRunning(true);

    const r = await fetch("/api/build", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ prompt }),
    });
    const { session_id } = await r.json();

    const es = new EventSource(`/api/stream/${session_id}`);
    esRef.current = es;
    es.addEventListener("agent_step", (e: MessageEvent) => {
      const ev: StreamEvent = JSON.parse(e.data);
      setEvents(prev => [...prev, ev]);
      if (ev.agent === "CoderAgent" && ev.payload?.files) {
        setFiles(ev.payload.files);
        if (!selected) {
          const first = Object.keys(ev.payload.files)[0];
          setSelected(first);
        }
      }
      if (ev.agent === "DeployAgent" && ev.payload?.download_url) {
        setDownloadUrl(ev.payload.download_url);
      }
    });
    es.addEventListener("complete", () => {
      setRunning(false);
      es.close();
    });
    es.onerror = () => { setRunning(false); es.close(); };
  }

  useEffect(() => () => { esRef.current?.close(); }, []);

  return (
    <div className="min-h-screen flex flex-col">
      <nav className="flex items-center justify-between px-6 py-4 border-b border-border">
        <div className="flex items-center gap-2 font-semibold">
          <Sparkles size={18} className="text-planner" /> VibeStudio · Studio
        </div>
        <div className="text-xs text-neutral-500">{running ? "Building…" : "Idle"}</div>
      </nav>

      <div className="flex-1 grid grid-cols-12 gap-4 p-4">
        {/* LEFT — chat */}
        <div className="col-span-12 lg:col-span-3 card p-4 flex flex-col gap-3 h-[calc(100vh-100px)]">
          <div className="text-sm font-medium">What agent should we vibe today?</div>
          <ChatInput value={prompt} onChange={setPrompt} onSubmit={submit} disabled={running} />
          <div className="text-xs text-neutral-500 mt-4">Try:</div>
          {["Summarize my Gmail into a daily Slack standup",
            "Categorize my expenses from a CSV and flag anomalies",
            "Find and summarize the top 5 AI papers on arxiv this week"].map(p => (
            <button key={p} onClick={() => setPrompt(p)}
              className="text-left text-xs text-neutral-400 hover:text-white truncate">▸ {p}</button>
          ))}
        </div>

        {/* CENTER — agent stream */}
        <div className="col-span-12 lg:col-span-5 card p-4 h-[calc(100vh-100px)] overflow-hidden flex flex-col">
          <div className="text-sm font-medium mb-3">🌀 Agent stream</div>
          <div className="grid gap-3 mb-4">
            {AGENTS.map(a => (
              <AgentBubble key={a} name={a}
                status={perAgentLatest[a]?.status ?? "idle"}
                message={perAgentLatest[a]?.message ?? ""} />
            ))}
          </div>
          <div className="mt-2 overflow-y-auto text-xs font-mono text-neutral-500 space-y-1 border-t border-border pt-3">
            {events.map((e, i) => (
              <div key={i} className="truncate">
                <span className="text-neutral-600">[{e.agent}]</span> {e.message}
              </div>
            ))}
          </div>
        </div>

        {/* RIGHT — code + download */}
        <div className="col-span-12 lg:col-span-4 card p-4 h-[calc(100vh-100px)] flex flex-col">
          <div className="text-sm font-medium mb-3">📄 Generated project</div>
          <div className="grid grid-cols-3 gap-3 flex-1 min-h-0">
            <FileTree files={Object.keys(files)} selected={selected} onSelect={setSelected} />
            <div className="col-span-2 min-h-0">
              <CodeStream filename={selected} content={selected ? files[selected] : ""} />
            </div>
          </div>
          <DownloadPanel downloadUrl={downloadUrl} />
        </div>
      </div>
    </div>
  );
}

export default function StudioPage() {
  return (
    <Suspense fallback={<StudioLoading />}>
      <StudioContent />
    </Suspense>
  );
}
