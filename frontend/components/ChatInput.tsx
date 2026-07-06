import { Send } from "lucide-react";

export default function ChatInput({
  value, onChange, onSubmit, disabled,
}: { value: string; onChange: (v: string) => void; onSubmit: () => void; disabled?: boolean }) {
  return (
    <div className="flex flex-col gap-2">
      <textarea
        className="w-full h-40 bg-black border border-border rounded-xl p-3 text-sm outline-none focus:border-planner resize-none"
        placeholder="Describe the agent you want… e.g. 'Summarize my Gmail into a daily Slack standup'"
        value={value}
        onChange={(e) => onChange(e.target.value)}
        onKeyDown={(e) => {
          if (e.key === "Enter" && (e.metaKey || e.ctrlKey)) onSubmit();
        }}
        disabled={disabled}
      />
      <button
        onClick={onSubmit}
        disabled={disabled || !value.trim()}
        className="inline-flex items-center justify-center gap-2 rounded-xl bg-white text-black font-medium py-2 disabled:opacity-40"
      >
        <Send size={14} /> Build agent
      </button>
      <div className="text-[10px] text-neutral-600">⌘ + Enter to send</div>
    </div>
  );
}
