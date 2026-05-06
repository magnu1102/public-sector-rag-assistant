import type { AskRequest, AskResponse, DocumentOut } from "./types";

const BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE_URL}${path}`, {
    headers: { "Content-Type": "application/json", ...(init?.headers ?? {}) },
    ...init,
  });
  if (!res.ok) {
    const body = await res.text().catch(() => "");
    throw new Error(`${res.status} ${res.statusText}${body ? `: ${body}` : ""}`);
  }
  return res.json() as Promise<T>;
}

export const api = {
  listDocuments: () => request<DocumentOut[]>("/documents"),
  ask: (payload: AskRequest) =>
    request<AskResponse>("/ask", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
};
