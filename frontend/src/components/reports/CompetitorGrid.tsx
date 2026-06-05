"use client";

import type { CompetitorAnalysis } from "@/lib/types";

interface Props {
  analysis: CompetitorAnalysis;
}

export function CompetitorGrid({ analysis }: Props) {
  if (!analysis) return null;

  return (
    <div className="space-y-6">
      {/* Competitors */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        {(analysis.competitors ?? []).map((comp, i) => (
          <div key={i} className="bg-bg-card border border-slate-700 rounded-xl p-5">
            <div className="flex items-start justify-between mb-3">
              <div>
                <h3 className="font-semibold text-white">{comp.name}</h3>
                {comp.funding && <span className="text-xs text-accent mt-0.5 block">Funding: {comp.funding}</span>}
              </div>
            </div>
            <p className="text-slate-400 text-sm mb-3">{comp.description}</p>
            <div className="grid grid-cols-2 gap-3">
              <div>
                <p className="text-xs font-semibold text-green-400 mb-1.5">Strengths</p>
                <ul className="space-y-1">
                  {(comp.strengths ?? []).map((s, j) => (
                    <li key={j} className="text-xs text-slate-400 flex gap-1"><span className="text-green-400">+</span>{s}</li>
                  ))}
                </ul>
              </div>
              <div>
                <p className="text-xs font-semibold text-red-400 mb-1.5">Weaknesses</p>
                <ul className="space-y-1">
                  {(comp.weaknesses ?? []).map((w, j) => (
                    <li key={j} className="text-xs text-slate-400 flex gap-1"><span className="text-red-400">−</span>{w}</li>
                  ))}
                </ul>
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* SWOT */}
      {analysis.swot && (
        <div className="bg-bg-card border border-slate-700 rounded-2xl p-6">
          <h3 className="text-sm font-semibold text-white mb-4">SWOT Analysis</h3>
          <div className="grid grid-cols-2 gap-4">
            {[
              { key: "strengths", label: "Strengths", color: "text-green-400", bg: "bg-green-500/10 border-green-500/20" },
              { key: "weaknesses", label: "Weaknesses", color: "text-red-400", bg: "bg-red-500/10 border-red-500/20" },
              { key: "opportunities", label: "Opportunities", color: "text-blue-400", bg: "bg-blue-500/10 border-blue-500/20" },
              { key: "threats", label: "Threats", color: "text-orange-400", bg: "bg-orange-500/10 border-orange-500/20" },
            ].map(({ key, label, color, bg }) => (
              <div key={key} className={`border rounded-xl p-4 ${bg}`}>
                <p className={`text-xs font-semibold ${color} mb-2`}>{label}</p>
                <ul className="space-y-1.5">
                  {((analysis.swot as unknown as Record<string, string[]>)[key] ?? []).map((item, i) => (
                    <li key={i} className="text-xs text-slate-300">{item}</li>
                  ))}
                </ul>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* TAM + Positioning */}
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
        <div className="bg-bg-card border border-slate-700 rounded-xl p-5">
          <p className="text-xs text-slate-500 mb-1">Total Addressable Market</p>
          <p className="text-white font-medium">{analysis.tam_estimate}</p>
        </div>
        <div className="bg-bg-card border border-slate-700 rounded-xl p-5">
          <p className="text-xs text-slate-500 mb-1">Market Gap</p>
          <p className="text-white font-medium">{analysis.market_gap}</p>
        </div>
        <div className="bg-bg-card border border-slate-700 rounded-xl p-5 sm:col-span-2">
          <p className="text-xs text-slate-500 mb-1">Positioning Recommendation</p>
          <p className="text-accent font-medium">{analysis.positioning_recommendation}</p>
        </div>
      </div>
    </div>
  );
}
