import { Download, Cloud } from "lucide-react";

export default function DownloadPanel({ downloadUrl }: { downloadUrl: string | null }) {
  return (
    <div className="mt-3 flex gap-2">
      <a
        href={downloadUrl ?? "#"}
        aria-disabled={!downloadUrl}
        className={`flex-1 inline-flex items-center justify-center gap-2 rounded-xl py-2 text-sm font-medium ${
          downloadUrl ? "bg-white text-black hover:bg-neutral-200" : "bg-neutral-900 text-neutral-600 pointer-events-none"
        }`}
      >
        <Download size={14} /> Download ZIP
      </a>
      <button
        disabled
        className="flex-1 inline-flex items-center justify-center gap-2 rounded-xl py-2 text-sm bg-neutral-900 text-neutral-500"
        title="Set CLOUD_RUN_ENABLED=true to enable"
      >
        <Cloud size={14} /> Deploy Cloud
      </button>
    </div>
  );
}
