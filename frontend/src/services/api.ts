import type { ChatResponse, FormulationResponse, Jurisdiction, Language } from "@/types/api";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000/api/v1";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    ...init,
    headers: { "Content-Type": "application/json", ...init?.headers },
    cache: "no-store",
  });
  if (!response.ok) {
    const body = await response.json().catch(() => null);
    throw new Error(body?.detail ?? `Request failed (${response.status})`);
  }
  if (response.status === 204) return undefined as T;
  return response.json() as Promise<T>;
}

export const api = {
  chat: (payload: { conversation_id: string | null; message: string; jurisdiction: Jurisdiction; language: Language }) =>
    request<ChatResponse>("/chat", { method: "POST", body: JSON.stringify(payload) }),
  classify: (payload: Record<string, unknown>) =>
    request<FormulationResponse>("/formulation/classify", { method: "POST", body: JSON.stringify(payload) }),
  history: () => request<Array<{ id: string; title: string; updated_at: string }>>("/chat/history"),
  conversation: (id: string) => request<{ conversation_id: string; title: string; messages: Array<{ id: string; role: string; content: string; evidence_status?: string; citations: ChatResponse["citations"]; created_at: string }> }>(`/chat/${id}`),
  health: () => request<{ status: string; database: string }>("/health"),
  documents: () => request<Array<{ id: string; title: string; jurisdiction: string; review_status: string }>>("/documents"),
};
