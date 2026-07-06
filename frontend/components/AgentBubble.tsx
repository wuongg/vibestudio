import { CheckCircle2, XCircle, Circle } from "lucide-react";
import clsx from "clsx";

export type AgentStatus = "idle" | "working" | "done" | "error";

const COLOR: Record<string, string> = {
  PlannerAgent:   "text-planner   border-planner/40   bg-planner/5",
  ArchitectAgent: "text-architect border-architect/40 bg-architect/5",
  CoderAgent:     "text-coder     border-coder/40     bg-coder/5",
  CriticAgent:    "text-critic    border-critic/40    bg-critic/5",
  DeployAgent:    "text-deployer  border-deployer/40  bg-deployer/5",
};

const LABEL: Record<string, string> = {
  PlannerAgent: "🧠 Planner",
  ArchitectAgent: "🏛️ Architect",
  CoderAgent: "✍️ Coder",
  CriticAgent: "🧪 Critic",
  DeployAgent: "🚢 Deployer",
};

export default function AgentBubble({
  name, status, message,
}: { name: string; status: AgentStatus; message: string }) {
  return (
    <div className={clsx("border rounded-xl px-4 py-3 flex items-center gap-3", COLOR[name] ?? "border-border")}>
      <div className="w-4">
        {status === "working" && <span className="spinner" />}
        {status === "done" && <CheckCircle2 size={16} />}
        {status === "error" && <XCircle size={16} />}
        {status === "idle" && <Circle size={12} className="text-neutral-600" />}
      </div>
      <div className="text-sm font-medium w-32 shrink-0">{LABEL[name] ?? name}</div>
      <div className="text-xs text-neutral-300 truncate">{message || <span className="text-neutral-600">waiting…</span>}</div>
    </div>
  );
}
