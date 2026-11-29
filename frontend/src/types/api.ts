export type Jurisdiction = "INDIA" | "INTERNATIONAL" | "AUTO";
export type Language = "ENGLISH" | "HINDI" | "AUTO";

export interface Citation {
  citation_id: string;
  document_id: string;
  document_name: string;
  provision?: string | null;
  page_start?: number | null;
  page_end?: number | null;
  authority?: string | null;
  source_url?: string | null;
  version_date?: string | null;
  review_status: string;
  chunk_id: string;
  excerpt: string;
  similarity: number;
  citation_status: string;
}

export interface ChatResponse {
  conversation_id: string;
  message_id: string;
  answer: string;
  jurisdiction: Jurisdiction;
  language: Language;
  topic: string;
  evidence_status: string;
  citations: Citation[];
  abstained: boolean;
  disclaimer: string;
}

export interface FormulationResponse {
  preliminary_category: string;
  evidence_status: string;
  reasoning: string;
  missing_information: string[];
  citations: Citation[];
  disclaimer: string;
}
