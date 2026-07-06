import { FileText } from "lucide-react";
import clsx from "clsx";

export default function FileTree({
  files, selected, onSelect,
}: { files: string[]; selected: string | null; onSelect: (f: string) => void }) {
  return (
    <div className="border border-border rounded-xl p-2 overflow-y-auto text-xs">
      {files.length === 0 && <div className="text-neutral-600 p-2">No files yet</div>}
      {files.map(f => (
        <button key={f} onClick={() => onSelect(f)}
          className={clsx("w-full text-left flex items-center gap-2 px-2 py-1 rounded hover:bg-neutral-900",
            selected === f && "bg-neutral-900 text-white")}>
          <FileText size={12} className="shrink-0 text-neutral-500" />
          <span className="truncate">{f}</span>
        </button>
      ))}
    </div>
  );
}
