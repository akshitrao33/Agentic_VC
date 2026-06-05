"use client";

import { useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { api } from "@/lib/api";
import type { FinalReport } from "@/lib/types";
import { cn, getDecisionColor, getDecisionBg, formatCurrency, getScoreColor } from "@/lib/utils";
import { Scorecard } from "@/components/reports/Scorecard";
import { FinancialSummary } from "@/components/reports/FinancialSummary";
import { CompetitorGrid } from "@/components/reports/CompetitorGrid";
import { RoadmapTimeline } from "@/components/reports/RoadmapTimeline";
import { RevenueChart } from "@/components/charts/RevenueChart";
import { BurnRateChart } from "@/components/charts/BurnRateChart";
import { RiskHeatmap } from "@/components/charts/RiskHeatmap";

type Tab = "overview" | "financials" | "competition" | "roadmap" | "risks" | "agents";

const TABS: { id: Tab; label: string; icon: string }[] = [
  { id: "overview",    label: "Overview",    icon: "◈" },
  { id: "financials",  label: "Financials",  icon: "📊" },
  { id: "competition", label: "Competition", icon: "⚔️" },
  { id: "roadmap",     label: "Roadmap",     icon: "🗺" },
  { id: "risks",       label: "Risks",       icon: "⚠️" },
  { id: "agents",      label: "Agents",      icon: "🤖" },
];

export default function ReportPage() {
  const { id: sessionId } = useParams<{ id: string }>();
  const router = useRouter();
  const [report, setReport] = useState<FinalReport | null>(null);
  const [loading, setLoading] = useState(true);
  const [tab, setTab] = useState<Tab>("overview");
  const [generating, setGenerating] = useState(false);

  useEffect(() => {
    if (!sessionId) return;
    api.getReport(sessionId).then(setReport).catch(() => {}).finally(() => setLoading(false));
  }, [sessionId]);

  async function handleDownloadMemo() {
    setGenerating(true);
    try { await api.generateMemo(sessionId); window.open(api.getMemoDownloadUrl(sessionId)); }
    finally { setGenerating(false); }
  }

  if (loading) return (
    <div className="flex items-center justify-center min-h-[60vh] gap-3 text-slate-500">
      <div className="w-5 h-5 border-2 border-accent border-t-transparent rounded-full animate-spin" />
      <span className="text-sm">Loading report…</span>
    </div>
  );

  if (!report) return (
    <div className="flex flex-col items-center justify-center min-h-[60vh] gap-4 text-slate-500">
      <p className="text-sm">Report not found or analysis still running.</p>
      <button onClick={() => router.push(`/session/${sessionId}`)} className="text-accent hover:underline text-sm">← Back to boardroom</button>
    </div>
  );

  const decision = report.investment_decision ?? report.scorecard?.investment_decision ?? "CONDITIONAL";
  const scorecard = report.scorecard ?? {} as typeof report.scorecard;
  const fm = report.financial_model;
  const vt = report.vote_tally ?? {};

  return (
    <div className="min-h-[calc(100vh-56px)] flex flex-col">

      {/* ── Decision banner ───────────────────────────────────── */}
      <div className={cn("border-b border-white/5", getDecisionBg(decision))}>
        <div className="max-w-screen-xl mx-auto px-6 py-6 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-5">
          <div className="flex items-start gap-5">
            {/* Big decision badge */}
            <div className={cn("flex-shrink-0 w-16 h-16 rounded-2xl border flex items-center justify-center text-2xl font-black", getDecisionBg(decision))}>
              <span className={getDecisionColor(decision)}>
                {decision === "FUND" ? "✓" : decision === "REJECT" ? "✕" : "◎"}
              </span>
            </div>
            <div>
              <div className="flex items-center gap-3 flex-wrap mb-1">
                <span className={cn("text-2xl font-bold", getDecisionColor(decision))}>{decision}</span>
                <span className="text-slate-500 text-sm">·</span>
                <span className={cn("text-lg font-bold", getScoreColor(scorecard?.weighted_score ?? 0))}>
                  {(scorecard?.weighted_score ?? 0).toFixed(0)}<span className="text-slate-500 font-normal text-sm">/100</span>
                </span>
                <span className="text-slate-500 text-sm">·</span>
                <span className={cn("text-sm font-medium capitalize",
                  scorecard?.risk_level === "critical" ? "text-red-400" :
                  scorecard?.risk_level === "high" ? "text-orange-400" :
                  scorecard?.risk_level === "medium" ? "text-yellow-400" : "text-green-400"
                )}>{scorecard?.risk_level ?? "—"} risk</span>
              </div>
              <p className="text-slate-400 text-sm max-w-lg truncate">{report.startup_idea}</p>
            </div>
          </div>

          {/* Actions + vote count */}
          <div className="flex flex-col items-end gap-3">
            <div className="flex items-center gap-2">
              <button onClick={() => router.push(`/session/${sessionId}/scenario`)}
                className="px-3 py-1.5 rounded-lg border border-slate-700 text-slate-300 hover:border-accent/40 hover:text-white text-xs font-medium transition-all">
                Run Scenario
              </button>
              <button onClick={handleDownloadMemo} disabled={generating}
                className="px-3 py-1.5 rounded-lg bg-accent hover:bg-accent-dark disabled:opacity-40 text-white text-xs font-medium transition-all">
                {generating ? "Generating…" : "↓ Investment Memo"}
              </button>
            </div>
            <div className="flex items-center gap-3 text-xs">
              <span className="flex items-center gap-1.5"><span className="w-2 h-2 rounded-full bg-green-500" /><span className="text-slate-400">{vt.FUND ?? 0} Fund</span></span>
              <span className="flex items-center gap-1.5"><span className="w-2 h-2 rounded-full bg-red-500" /><span className="text-slate-400">{vt.REJECT ?? 0} Reject</span></span>
              <span className="flex items-center gap-1.5"><span className="w-2 h-2 rounded-full bg-yellow-500" /><span className="text-slate-400">{vt.CONDITIONAL ?? 0} Cond.</span></span>
            </div>
          </div>
        </div>
      </div>

      {/* ── Tab bar ───────────────────────────────────────────── */}
      <div className="flex-shrink-0 border-b border-white/5 bg-bg-card/40 glass sticky top-14 z-30">
        <div className="max-w-screen-xl mx-auto px-6">
          <div className="flex gap-0.5 overflow-x-auto">
            {TABS.map((t) => (
              <button key={t.id} onClick={() => setTab(t.id)}
                className={cn(
                  "flex items-center gap-1.5 px-4 py-3.5 text-xs font-medium border-b-2 whitespace-nowrap transition-all",
                  tab === t.id
                    ? "border-accent text-white"
                    : "border-transparent text-slate-500 hover:text-slate-300 hover:border-slate-600"
                )}>
                <span>{t.icon}</span>{t.label}
              </button>
            ))}
            <div className="ml-auto flex items-center">
              <button onClick={() => router.push(`/session/${sessionId}`)}
                className="px-3 py-3.5 text-xs text-slate-600 hover:text-slate-400 transition-colors whitespace-nowrap">
                ← Boardroom
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* ── Tab content ───────────────────────────────────────── */}
      <div className="flex-1">
        <div className="max-w-screen-xl mx-auto px-6 py-8 animate-fade-in">

          {tab === "overview" && (
            <div className="grid grid-cols-1 xl:grid-cols-3 gap-6">
              {/* Left col */}
              <div className="xl:col-span-2 space-y-6">
                {/* Executive summary */}
                <div className="bg-bg-card border border-slate-800 rounded-2xl p-6">
                  <p className="section-label mb-3">Executive Summary</p>
                  <p className="text-slate-300 text-sm leading-relaxed">
                    {report.executive_summary || scorecard?.executive_summary || "Summary not available."}
                  </p>
                </div>

                {/* Conditions (if CONDITIONAL) */}
                {decision === "CONDITIONAL" && scorecard?.conditions && (
                  <div className="bg-yellow-500/5 border border-yellow-500/20 rounded-2xl p-5">
                    <p className="section-label text-yellow-500/70 mb-2">Funding Conditions</p>
                    <p className="text-yellow-200/80 text-sm leading-relaxed">{scorecard.conditions}</p>
                  </div>
                )}

                {/* Strengths + Concerns side by side */}
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                  <div className="bg-bg-card border border-slate-800 rounded-2xl p-5">
                    <p className="section-label text-green-500/60 mb-3">Key Strengths</p>
                    <ul className="space-y-2.5">
                      {(report.key_strengths ?? []).map((s, i) => (
                        <li key={i} className="flex gap-2.5 text-sm text-slate-300">
                          <span className="text-green-400 flex-shrink-0 mt-0.5">+</span>{s}
                        </li>
                      ))}
                    </ul>
                  </div>
                  <div className="bg-bg-card border border-slate-800 rounded-2xl p-5">
                    <p className="section-label text-red-500/60 mb-3">Key Concerns</p>
                    <ul className="space-y-2.5">
                      {(report.key_concerns ?? []).map((c, i) => (
                        <li key={i} className="flex gap-2.5 text-sm text-slate-300">
                          <span className="text-red-400 flex-shrink-0 mt-0.5">−</span>{c}
                        </li>
                      ))}
                    </ul>
                  </div>
                </div>

                {/* Next steps */}
                {(report.next_steps ?? []).length > 0 && (
                  <div className="bg-bg-card border border-slate-800 rounded-2xl p-5">
                    <p className="section-label mb-3">Recommended Next Steps</p>
                    <ol className="space-y-2">
                      {(report.next_steps ?? []).map((s, i) => (
                        <li key={i} className="flex gap-3 text-sm text-slate-300">
                          <span className="flex-shrink-0 w-5 h-5 rounded-full bg-accent/15 border border-accent/20 flex items-center justify-center text-accent text-[10px] font-bold">{i + 1}</span>
                          {s}
                        </li>
                      ))}
                    </ol>
                  </div>
                )}
              </div>

              {/* Right col — Scorecard */}
              <div>
                <Scorecard scorecard={scorecard} />
              </div>
            </div>
          )}

          {tab === "financials" && (
            <div className="space-y-6">
              <FinancialSummary financial={fm} />
              <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">
                <RevenueChart projections={fm?.revenue_projections ?? []} best={fm?.best_case_revenue_y3} worst={fm?.worst_case_revenue_y3} />
                <BurnRateChart financial={fm} />
              </div>
            </div>
          )}

          {tab === "competition" && <CompetitorGrid analysis={report.competitor_analysis} />}
          {tab === "roadmap" && <RoadmapTimeline roadmap={report.roadmap} />}

          {tab === "risks" && (
            <div className="space-y-4">
              <RiskHeatmap risks={report.risk_matrix?.risks ?? []} />
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                {(report.risk_matrix?.risks ?? []).map((r, i) => (
                  <div key={i} className="bg-bg-card border border-slate-800 rounded-xl p-4">
                    <div className="flex items-center gap-2 mb-2">
                      <span className="font-medium text-sm text-white">{r.risk_name}</span>
                      <span className={cn("ml-auto text-[10px] px-2 py-0.5 rounded-full font-semibold",
                        r.impact === "critical" ? "bg-red-500/15 text-red-400" :
                        r.impact === "high" ? "bg-orange-500/15 text-orange-400" :
                        r.impact === "medium" ? "bg-yellow-500/15 text-yellow-400" :
                        "bg-green-500/15 text-green-400"
                      )}>{r.impact?.toUpperCase()}</span>
                    </div>
                    <p className="text-xs text-slate-500 mb-2">{r.probability} probability</p>
                    <p className="text-xs text-slate-400 leading-relaxed">{r.mitigation}</p>
                  </div>
                ))}
              </div>
            </div>
          )}

          {tab === "agents" && (
            <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
              {Object.entries(report.agent_analyses ?? {}).map(([agentName, data]) => {
                const analysis = (data as Record<string, unknown>).round1 as Record<string, unknown>;
                if (!analysis) return null;
                const emojis: Record<string, string> = { CEO:"👔",CTO:"💻",CFO:"📊",CPO:"🎯",CMO:"📣",VC:"💰",Legal:"⚖️",Operations:"⚙️",Risk:"🔴",Moderator:"🎙️" };
                return (
                  <div key={agentName} className="bg-bg-card border border-slate-800 rounded-xl p-5 card-glow">
                    <div className="flex items-center gap-3 mb-3">
                      <div className="w-9 h-9 rounded-xl bg-white/5 flex items-center justify-center text-lg">{emojis[agentName] ?? "🤖"}</div>
                      <div>
                        <p className="text-sm font-semibold text-white">{agentName}</p>
                        <p className="text-xs text-slate-500">
                          {analysis.stance as string} · {analysis.confidence_score as number}% confidence
                        </p>
                      </div>
                      <div className="ml-auto">
                        {report.votes?.[agentName]?.vote && (
                          <span className={cn("text-[10px] px-2 py-0.5 rounded-full font-bold",
                            report.votes[agentName].vote === "FUND" ? "vote-fund" :
                            report.votes[agentName].vote === "REJECT" ? "vote-reject" : "vote-conditional"
                          )}>{report.votes[agentName].vote}</span>
                        )}
                      </div>
                    </div>
                    <p className="text-xs text-slate-400 leading-relaxed mb-3">{analysis.summary as string}</p>
                    {(analysis.key_findings as string[] ?? []).length > 0 && (
                      <ul className="space-y-1 pt-3 border-t border-slate-800">
                        {(analysis.key_findings as string[]).slice(0, 3).map((f, i) => (
                          <li key={i} className="text-[11px] text-slate-500 flex gap-1.5">
                            <span className="text-accent/50 mt-0.5">›</span>{f}
                          </li>
                        ))}
                      </ul>
                    )}
                  </div>
                );
              })}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
