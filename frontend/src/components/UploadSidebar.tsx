import { useCallback, useEffect, useRef, useState } from "react";
import { fetchStats, uploadPaper } from "../api";

export default function UploadSidebar() {
  const inputRef = useRef<HTMLInputElement>(null);
  const [chunkCount, setChunkCount] = useState<number | null>(null);
  const [uploading, setUploading] = useState(false);
  const [status, setStatus] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const refreshStats = useCallback(async () => {
    const stats = await fetchStats();
    setChunkCount(stats.document_chunks);
  }, []);

  useEffect(() => {
    void refreshStats();
  }, [refreshStats]);

  const handleFile = async (file: File) => {
    setUploading(true);
    setError(null);
    setStatus(`Indexing ${file.name}…`);
    try {
      const result = await uploadPaper(file);
      setStatus(result.message);
      await refreshStats();
    } catch (e) {
      setError(e instanceof Error ? e.message : "Upload failed");
      setStatus(null);
    } finally {
      setUploading(false);
    }
  };

  const onDrop = (e: React.DragEvent) => {
    e.preventDefault();
    const file = e.dataTransfer.files[0];
    if (file) void handleFile(file);
  };

  return (
    <aside className="flex w-80 shrink-0 flex-col border-r border-[var(--color-border)] bg-[var(--color-panel)]">
      <div className="border-b border-[var(--color-border)] px-5 py-4">
        <h1 className="text-lg font-semibold tracking-tight text-white">
          Medical RAG
        </h1>
        <p className="mt-1 text-xs text-[var(--color-muted)]">
          Upload papers to expand the knowledge base in real time.
        </p>
      </div>

      <div className="flex flex-1 flex-col gap-4 p-5">
        <div
          role="button"
          tabIndex={0}
          onDragOver={(e) => e.preventDefault()}
          onDrop={onDrop}
          onClick={() => inputRef.current?.click()}
          onKeyDown={(e) => e.key === "Enter" && inputRef.current?.click()}
          className="flex cursor-pointer flex-col items-center justify-center rounded-xl border-2 border-dashed border-[var(--color-border)] bg-[var(--color-surface)]/50 px-4 py-10 text-center transition hover:border-[var(--color-accent)] hover:bg-[var(--color-accent)]/5"
        >
          <span className="text-3xl opacity-60">📄</span>
          <p className="mt-3 text-sm font-medium text-slate-200">
            Drop PDF or TXT here
          </p>
          <p className="mt-1 text-xs text-[var(--color-muted)]">or click to browse</p>
          <input
            ref={inputRef}
            type="file"
            accept=".pdf,.txt,.md"
            className="hidden"
            onChange={(e) => {
              const file = e.target.files?.[0];
              if (file) void handleFile(file);
              e.target.value = "";
            }}
          />
        </div>

        {uploading && (
          <p className="text-xs text-[var(--color-accent)] animate-pulse">Processing…</p>
        )}
        {status && !error && (
          <p className="rounded-lg bg-emerald-500/10 px-3 py-2 text-xs text-emerald-300">
            {status}
          </p>
        )}
        {error && (
          <p className="rounded-lg bg-red-500/10 px-3 py-2 text-xs text-red-300">{error}</p>
        )}

        <button
          type="button"
          onClick={() => void refreshStats()}
          className="text-left text-xs text-[var(--color-muted)] underline-offset-2 hover:text-[var(--color-accent)] hover:underline"
        >
          Refresh index stats
        </button>
        {chunkCount !== null && (
          <p className="font-mono text-xs text-[var(--color-muted)]">
            Indexed chunks: <span className="text-slate-200">{chunkCount}</span>
          </p>
        )}
      </div>

      <div className="border-t border-[var(--color-border)] px-5 py-4 text-[10px] leading-relaxed text-[var(--color-muted)]">
        LangGraph pipeline: validate → retrieve → filter → generate → score.
        Not for clinical decision-making.
      </div>
    </aside>
  );
}
