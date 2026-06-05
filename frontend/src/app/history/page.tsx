"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { api } from "@/lib/api";
import type { SessionSummary } from "@/lib/types";
import { cn, getDecisionColor, getDecisionBg } from "@/lib/utils";

export default function HistoryPage() {
  const router = useRouter();
  const [sessions, setSessions] = useState<SessionSummary[]>([]);
  const [loading, setLoading] = useState(true);
  const [confirmDelete, setConfirmDelete] = useState<string | null>(null);
  const [deleting, setDeleting] = useState<string | null>(null);

  useEffect(() => {
    api.getSessions(20).then(({ sessions }) => setSessions(sessions)).finally(() => setLoading(false));
  }, []);

  async function handleDelete(e: React.MouseEvent, sessionId: string) {
    e.stopPropagation(); // prevent row click navigating

    if (confirmDelete !== sessionId) {
      setConfirmDelete(sessionId);
      return;
    }

    setDeleting(sessionId);
    try {
      await api.deleteSession(sessionId);
      setSessions((prev) => prev.filter((s) => s.id !== sessionId));
    } catch {
      // silently ignore — session may already be gone
    } finally {
      setDeleting(null);
      setConfirmDelete(null);
    }
  }

  function cancelDelete(e: React.MouseEvent) {
    e.stopPropagation();
    setConfirmDelete(null);
  }

  return (
    <div className="min-h-[calc(100vh-56px)]">
      {/* Header */}
      <div className="border-b border-white/5 bg-bg-card/40 glass">
        <div className="max-w-screen-xl mx-auto px-6 py-5 flex items-center justify-between">
          <div>
            <h1 className="text-xl font-bold text-white">Analysis History</h1>
            <p className="text-slate-500 text-xs mt-0.5">{sessions.length} previous boardroom evaluations</p>
          </div>
          <button onClick={() => router.push("/")}
            className="px-4 py-1.5 bg-accent hover:bg-accent-dark text-white text-xs font-semibold rounded-lg transition-colors">
            + New Analysis
          </button>
        </div>
      </div>

      <div className="max-w-screen-xl mx-auto px-6 py-8">
        {loading ? (
          <div className="flex items-center justify-center h-48 gap-3 text-slate-500">
            <div className="w-5 h-5 border-2 border-accent border-t-transparent rounded-full animate-spin" />
            <span className="text-sm">Loading…</span>
          </div>
        ) : sessions.length === 0 ? (
          <div className="flex flex-col items-center justify-center h-64 gap-4 text-slate-500">
            <span className="text-5xl">🏛️</span>
            <p className="text-base font-medium text-slate-400">No analyses yet</p>
            <p className="text-sm text-slate-600">Submit your first startup idea to get started.</p>
            <button onClick={() => router.push("/")}
              className="mt-2 px-4 py-2 bg-accent hover:bg-accent-dark text-white text-sm font-medium rounded-lg transition-colors">
              Launch First Analysis →
            </button>
          </div>
        ) : (
          <div className="space-y-2">
            {/* Column headers */}
            <div className="grid grid-cols-12 gap-4 px-4 mb-1">
              <span className="col-span-4 section-label">Startup Idea</span>
              <span className="col-span-2 section-label">Decision</span>
              <span className="col-span-2 section-label">Score</span>
              <span className="col-span-2 section-label">Date</span>
              <span className="col-span-1 section-label">Status</span>
              <span className="col-span-1 section-label"></span>
            </div>

            {sessions.map((s) => (
              <div key={s.id}
                onClick={() => router.push(`/session/${s.id}/report`)}
                className="group grid grid-cols-12 gap-4 items-center px-4 py-3.5 bg-bg-card border border-slate-800 rounded-xl transition-all cursor-pointer card-glow">

                {/* Idea */}
                <div className="col-span-4 flex items-center gap-3 min-w-0">
                  <div className={cn("flex-shrink-0 w-1.5 h-8 rounded-full",
                    s.status === "complete" ? "bg-accent" :
                    s.status === "running"  ? "bg-yellow-400 animate-pulse" :
                    s.status === "error"    ? "bg-red-500/50" :
                    "bg-slate-700"
                  )} />
                  <div className="min-w-0">
                    <p className="text-sm text-white truncate font-medium">{s.startup_idea}</p>
                    <p className="text-[10px] text-slate-600 font-mono">{s.id.slice(0, 8)}</p>
                  </div>
                </div>

                {/* Decision */}
                <div className="col-span-2">
                  {s.investment_decision && s.investment_decision !== "UNKNOWN" ? (
                    <span className={cn("text-xs px-2.5 py-1 rounded-full font-semibold border",
                      getDecisionBg(s.investment_decision), getDecisionColor(s.investment_decision))}>
                      {s.investment_decision}
                    </span>
                  ) : <span className="text-xs text-slate-600">—</span>}
                </div>

                {/* Score */}
                <div className="col-span-2">
                  {s.weighted_score != null
                    ? <span className="text-sm font-bold text-white">
                        {s.weighted_score.toFixed(0)}
                        <span className="text-slate-600 font-normal">/100</span>
                      </span>
                    : <span className="text-xs text-slate-600">—</span>}
                </div>

                {/* Date */}
                <div className="col-span-2">
                  <span className="text-xs text-slate-500">
                    {new Date(s.created_at).toLocaleDateString()}
                  </span>
                </div>

                {/* Status */}
                <div className="col-span-1">
                  <span className={cn("text-[10px] font-medium px-2 py-0.5 rounded-full",
                    s.status === "complete" ? "bg-green-500/10 text-green-400" :
                    s.status === "running"  ? "bg-yellow-500/10 text-yellow-400" :
                    "bg-red-500/10 text-red-400"
                  )}>{s.status}</span>
                </div>

                {/* Delete */}
                <div className="col-span-1 flex items-center justify-end">
                  {confirmDelete === s.id ? (
                    <div className="flex items-center gap-1" onClick={(e) => e.stopPropagation()}>
                      <button
                        onClick={(e) => handleDelete(e, s.id)}
                        disabled={deleting === s.id}
                        className="text-[10px] px-2 py-1 bg-red-500/20 hover:bg-red-500/40 text-red-400 rounded font-medium transition-colors"
                      >
                        {deleting === s.id ? "…" : "Yes"}
                      </button>
                      <button
                        onClick={cancelDelete}
                        className="text-[10px] px-2 py-1 bg-slate-700 hover:bg-slate-600 text-slate-300 rounded font-medium transition-colors"
                      >
                        No
                      </button>
                    </div>
                  ) : (
                    <button
                      onClick={(e) => handleDelete(e, s.id)}
                      className="opacity-0 group-hover:opacity-100 p-1.5 rounded-lg hover:bg-red-500/15 text-slate-600 hover:text-red-400 transition-all"
                      title="Delete"
                    >
                      <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                        <path d="M3 6h18M8 6V4h8v2M19 6l-1 14H6L5 6"/>
                      </svg>
                    </button>
                  )}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
