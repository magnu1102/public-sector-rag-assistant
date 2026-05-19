// Mirrors backend/app/schemas.py. Keep in sync if those change.

export interface DocumentOut {
  id: string;
  title: string;
  source_url: string | null;
  organization: string | null;
  doc_type: string | null;
  language: string | null;
  chunk_count: number;
  created_at: string;
}

export interface RetrievedChunk {
  chunk_id: string;
  document_id: string;
  document_title: string;
  organization: string | null;
  source_url: string | null;
  section: string | null;
  page: number | null;
  chunk_index: number;
  score: number; // cosine similarity in [0, 1]
  content: string;
}

export interface AskRequest {
  question: string;
}

export interface AskResponse {
  answer: string;
  refused: boolean;
  citations: number[]; // 1-indexed excerpt numbers
  sources: RetrievedChunk[];
}
