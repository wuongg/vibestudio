"use client";
import Editor from "@monaco-editor/react";

function langOf(name: string | null) {
  if (!name) return "plaintext";
  if (name.endsWith(".py")) return "python";
  if (name.endsWith(".md")) return "markdown";
  if (name.endsWith(".json")) return "json";
  if (name === "requirements.txt" || name.endsWith(".txt")) return "plaintext";
  return "plaintext";
}

export default function CodeStream({ filename, content }: { filename: string | null; content: string }) {
  return (
    <div className="border border-border rounded-xl overflow-hidden h-full flex flex-col">
      <div className="px-3 py-2 text-xs text-neutral-400 border-b border-border">
        {filename ?? "no file selected"}
      </div>
      <div className="flex-1 min-h-0">
        <Editor
          height="100%"
          theme="vs-dark"
          language={langOf(filename)}
          value={content || "// waiting for CoderAgent…"}
          options={{ readOnly: true, minimap: { enabled: false }, fontSize: 12, scrollBeyondLastLine: false }}
        />
      </div>
    </div>
  );
}
