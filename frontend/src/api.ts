import type { ChatResponse, UploadResponse } from "./types";

const API_BASE = "";

export async function sendQuestion(question: string): Promise<ChatResponse> {
  const res = await fetch(`${API_BASE}/api/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question }),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail ?? "Failed to get an answer.");
  }
  return res.json();
}

export async function uploadPaper(file: File): Promise<UploadResponse> {
  const form = new FormData();
  form.append("file", file);
  const res = await fetch(`${API_BASE}/api/upload`, {
    method: "POST",
    body: form,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(typeof err.detail === "string" ? err.detail : "Upload failed.");
  }
  return res.json();
}

export async function fetchStats(): Promise<{ document_chunks: number }> {
  const res = await fetch(`${API_BASE}/api/stats`);
  if (!res.ok) return { document_chunks: 0 };
  return res.json();
}
