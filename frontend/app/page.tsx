"use client";
import Link from "next/link";
import { Sparkles, ArrowRight, Wand2, ShieldCheck, Rocket } from "lucide-react";

const EXAMPLES = [
  { title: "📮 Gmail → Slack Standup", prompt: "Summarize my Gmail into a daily Slack standup" },
  { title: "💰 Finance Auditor",       prompt: "Categorize my expenses from a CSV and flag anomalies" },
  { title: "📚 Research Companion",    prompt: "Find and summarize the top 5 AI papers on arxiv this week" },
];

export default function Home() {
  return (
    <main className="min-h-screen gradient-hero">
      <nav className="flex items-center justify-between px-8 py-5 border-b border-border">
        <div className="flex items-center gap-2 text-lg font-semibold">
          <Sparkles size={20} className="text-planner" /> VibeStudio
        </div>
        <a href="https://github.com" className="text-sm text-neutral-400 hover:text-white">GitHub</a>
      </nav>

      <section className="max-w-5xl mx-auto px-8 pt-24 pb-16 text-center">
        <span className="pill border-planner/30 text-planner">Kaggle Vibe Coding Capstone · Freestyle Track</span>
        <h1 className="mt-6 text-5xl md:text-6xl font-bold tracking-tight">
          Vibe code your own <span className="text-planner">AI agents</span>.
        </h1>
        <p className="mt-6 text-lg text-neutral-400 max-w-2xl mx-auto">
          Describe what you want. VibeStudio orchestrates 5 specialist agents to plan,
          architect, code, test, and ship a working multi-agent system — no boilerplate.
        </p>
        <div className="mt-10 flex justify-center gap-3">
          <Link href="/studio" className="inline-flex items-center gap-2 rounded-xl bg-white text-black font-medium px-5 py-3 hover:bg-neutral-200">
            Open Studio <ArrowRight size={16} />
          </Link>
        </div>
      </section>

      <section className="max-w-5xl mx-auto px-8 pb-24 grid gap-4 md:grid-cols-3">
        {EXAMPLES.map((ex) => (
          <Link key={ex.title} href={`/studio?prompt=${encodeURIComponent(ex.prompt)}`}
                className="card p-5 hover:border-planner transition">
            <div className="text-sm font-medium">{ex.title}</div>
            <div className="mt-2 text-sm text-neutral-400">"{ex.prompt}"</div>
            <div className="mt-4 text-xs text-planner inline-flex items-center gap-1">Try this <ArrowRight size={12}/></div>
          </Link>
        ))}
      </section>

      <section className="max-w-5xl mx-auto px-8 pb-24 grid gap-6 md:grid-cols-3 text-sm">
        <div className="card p-5">
          <Wand2 size={18} className="text-architect" />
          <div className="mt-3 font-medium">Multi-agent ADK</div>
          <p className="mt-1 text-neutral-400">5 specialist sub-agents orchestrated by a root VibeStudioAgent, built on Google's Agent Development Kit.</p>
        </div>
        <div className="card p-5">
          <ShieldCheck size={18} className="text-coder" />
          <div className="mt-3 font-medium">Security by design</div>
          <p className="mt-1 text-neutral-400">Prompt guard · sandbox · MCP allowlist · secret redactor. Every generated agent is validated before download.</p>
        </div>
        <div className="card p-5">
          <Rocket size={18} className="text-deployer" />
          <div className="mt-3 font-medium">Ship in seconds</div>
          <p className="mt-1 text-neutral-400">Download a runnable project or deploy to Cloud Run in one click. Every build is saved to the agent registry via a custom MCP server.</p>
        </div>
      </section>

      <footer className="border-t border-border py-8 text-center text-xs text-neutral-500">
        Built with Google ADK · Gemini 2.0 Flash · MCP · Next.js
      </footer>
    </main>
  );
}
