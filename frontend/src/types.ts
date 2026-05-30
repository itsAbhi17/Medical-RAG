export interface SourceCitation {
  id: number;
  source: string;
  excerpt: string;
}

export interface ChatResponse {
  answer: string;
  confidence: number;
  sources: SourceCitation[];
  is_valid: boolean;
}

export interface UploadResponse {
  filename: string;
  chunks_added: number;
  message: string;
}

export interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  confidence?: number;
  sources?: SourceCitation[];
}
