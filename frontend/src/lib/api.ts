import type { StartupInput, FinalReport, SessionSummary } from "./types";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

async function apiFetch<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) {
    const error = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(error.detail || `API error ${res.status}`);
  }
  return res.json();
}

export const api = {
  async startAnalysis(input: StartupInput): Promise<{ session_id: string; stream_url: string }> {
    return apiFetch("/api/analyze", {
      method: "POST",
      body: JSON.stringify(input),
    });
  },

  async getReport(sessionId: string): Promise<FinalReport> {
    return apiFetch(`/api/reports/${sessionId}`);
  },

  async getScorecard(sessionId: string) {
    return apiFetch(`/api/reports/${sessionId}/scorecard`);
  },

  async getSessions(limit = 20): Promise<{ sessions: SessionSummary[]; count: number }> {
    return apiFetch(`/api/sessions?limit=${limit}`);
  },

  async getSession(sessionId: string) {
    return apiFetch(`/api/sessions/${sessionId}`);
  },

  async deleteSession(sessionId: string): Promise<{ deleted: boolean }> {
    return apiFetch(`/api/sessions/${sessionId}`, { method: "DELETE" });
  },

  async simulateScenario(params: {
    session_id: string;
    marketing_budget_multiplier?: number;
    pricing_multiplier?: number;
    market_growth_rate?: number;
    competitor_entered?: boolean;
    team_size_change?: number;
    custom_assumption?: string;
  }) {
    return apiFetch("/api/scenarios/simulate", {
      method: "POST",
      body: JSON.stringify(params),
    });
  },

  async generateMemo(sessionId: string): Promise<{ download_url: string }> {
    return apiFetch(`/api/reports/${sessionId}/memo`, { method: "POST" });
  },

  getMemoDownloadUrl(sessionId: string): string {
    return `${API_BASE}/api/reports/${sessionId}/memo/download`;
  },

  getStreamUrl(sessionId: string): string {
    return `${API_BASE}/api/stream/${sessionId}`;
  },
};
