export type Role = 'user' | 'assistant';

export type Attachment = {
  type: 'image' | 'audio';
  mime?: string;
  url?: string;        // preferred: absolute URL from backend (/media/…)
  data_url?: string;   // fallback: inline data URI (e.g., data:image/png;base64,…)
  width?: number;
  height?: number;
  size_bytes?: number;
  alt?: string | null;
  duration_sec?: number;
  meta?: Record<string, any>;
};

export interface ChatMessage {
  id: string;
  role: Role;
  content: string;

  // image legacy + new attachments (image/audio)
  image?: string;
  attachments?: Attachment[];

  // RAG citations
  sources?: string[];

  // NEW: explicit pending flag so UI can render loader
  pending?: boolean;
}
