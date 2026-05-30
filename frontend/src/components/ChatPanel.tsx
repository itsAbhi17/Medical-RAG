import { useEffect, useRef, useState } from "react";
import { sendQuestion } from "../api";
import type { ChatMessage } from "../types";
import ChatMessageView from "./ChatMessage";

function newId() {
  return crypto.randomUUID();
}

const SUGGESTIONS = [
  "What does the literature say about metformin in type 2 diabetes?",
  "Summarize adverse effects reported in the uploaded clinical trial paper.",
  "How is hypertension diagnosis defined in the research context?",
];

export default function ChatPanel() {
  const [messages, setMessages] = useState<ChatMessage[]>([
    {
      id: newId(),
      role: "assistant",
      content:
        "Ask evidence-based medical research questions. Upload PDF or TXT papers in the sidebar to ground answers in your library.",
    },
  ]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  const ask = async (question: string) => {
    const q = question.trim();
    if (!q || loading) return;

    setMessages((m) => [...m, { id: newId(), role: "user", content: q }]);
    setInput("");
    setLoading(true);

    try {
      const res = await sendQuestion(q);
      setMessages((m) => [
        ...m,
        {
          id: newId(),
          role: "assistant",
          content: res.answer,
          confidence: res.confidence,
          sources: res.sources,
        },
      ]);
    } catch (e) {
      setMessages((m) => [
        ...m,
        {
          id: newId(),
          role: "assistant",
          content: e instanceof Error ? e.message : "Something went wrong.",
          confidence: 0,
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <main className="flex min-w-0 flex-1 flex-col">
      <header className="flex items-center justify-between border-b border-[var(--color-border)] px-6 py-4">
        <div>
          <h2 className="text-base font-semibold text-white">Research chat</h2>
          <p className="text-xs text-[var(--color-muted)]">
            Answers with confidence scores and source citations
          </p>
        </div>
      </header>

      <div className="flex-1 overflow-y-auto px-6 py-5">
        <div className="mx-auto flex max-w-3xl flex-col gap-4">
          {messages.map((msg) => (
            <ChatMessageView key={msg.id} message={msg} />
          ))}
          {loading && (
            <div className="text-sm text-[var(--color-muted)] animate-pulse">
              Running RAG pipeline…
            </div>
          )}
          <div ref={bottomRef} />
        </div>
      </div>

      {messages.length <= 2 && (
        <div className="flex flex-wrap gap-2 px-6 pb-2">
          {SUGGESTIONS.map((s) => (
            <button
              key={s}
              type="button"
              onClick={() => void ask(s)}
              className="rounded-full border border-[var(--color-border)] px-3 py-1.5 text-left text-xs text-[var(--color-muted)] transition hover:border-[var(--color-accent)] hover:text-slate-200"
            >
              {s}
            </button>
          ))}
        </div>
      )}

      <form
        className="border-t border-[var(--color-border)] px-6 py-4"
        onSubmit={(e) => {
          e.preventDefault();
          void ask(input);
        }}
      >
        <div className="mx-auto flex max-w-3xl gap-3">
          <input
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Ask a medical research question…"
            disabled={loading}
            className="flex-1 rounded-xl border border-[var(--color-border)] bg-[var(--color-panel)] px-4 py-3 text-sm text-white placeholder:text-[var(--color-muted)] outline-none focus:border-[var(--color-accent)] disabled:opacity-50"
          />
          <button
            type="submit"
            disabled={loading || !input.trim()}
            className="rounded-xl bg-[var(--color-accent)] px-5 py-3 text-sm font-medium text-white transition hover:bg-[var(--color-accent-dim)] disabled:opacity-40"
          >
            Send
          </button>
        </div>
      </form>
    </main>
  );
}
