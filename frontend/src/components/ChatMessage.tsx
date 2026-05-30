import type { ChatMessage as Message } from "../types";

function confidenceLabel(score: number): { text: string; className: string } {
  if (score >= 0.7) return { text: "High confidence", className: "text-emerald-400 bg-emerald-500/15" };
  if (score >= 0.45) return { text: "Moderate confidence", className: "text-amber-300 bg-amber-500/15" };
  return { text: "Low confidence", className: "text-orange-300 bg-orange-500/15" };
}

interface ChatMessageProps {
  message: Message;
}

export default function ChatMessage({ message }: ChatMessageProps) {
  const isUser = message.role === "user";

  if (isUser) {
    return (
      <div className="flex justify-end">
        <div className="max-w-[85%] rounded-2xl rounded-br-md bg-[var(--color-accent-dim)] px-4 py-3 text-sm text-white">
          {message.content}
        </div>
      </div>
    );
  }

  const conf =
    message.confidence !== undefined ? confidenceLabel(message.confidence) : null;

  return (
    <div className="flex justify-start">
      <div className="max-w-[90%] rounded-2xl rounded-bl-md border border-[var(--color-border)] bg-[var(--color-panel)] px-4 py-3">
        {conf && (
          <div className="mb-2 flex items-center gap-2">
            <span
              className={`rounded-full px-2.5 py-0.5 text-[10px] font-medium uppercase tracking-wide ${conf.className}`}
            >
              {conf.text}
            </span>
            <span className="font-mono text-[10px] text-[var(--color-muted)]">
              {(message.confidence! * 100).toFixed(0)}%
            </span>
          </div>
        )}
        <p className="whitespace-pre-wrap text-sm leading-relaxed text-slate-200">
          {message.content}
        </p>
        {message.sources && message.sources.length > 0 && (
          <div className="mt-4 border-t border-[var(--color-border)] pt-3">
            <p className="mb-2 text-[10px] font-semibold uppercase tracking-wider text-[var(--color-muted)]">
              Sources
            </p>
            <ul className="space-y-2">
              {message.sources.map((s) => (
                <li
                  key={s.id}
                  className="rounded-lg bg-[var(--color-surface)]/80 px-3 py-2 text-xs"
                >
                  <span className="font-mono text-[var(--color-accent)]">[{s.id}]</span>{" "}
                  <span className="font-medium text-slate-300">{s.source}</span>
                  <p className="mt-1 line-clamp-3 text-[var(--color-muted)]">{s.excerpt}</p>
                </li>
              ))}
            </ul>
          </div>
        )}
      </div>
    </div>
  );
}
