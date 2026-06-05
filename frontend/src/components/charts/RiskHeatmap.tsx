"use client";

import { cn } from "@/lib/utils";
import type { RiskItem } from "@/lib/types";

interface Props {
  risks: RiskItem[];
}

const IMPACT_ORDER = ["critical", "high", "medium", "low"];
const PROB_ORDER = ["high", "medium", "low"];

const CELL_COLOR: Record<string, string> = {
  "critical-high": "bg-red-500",
  "critical-medium": "bg-red-400",
  "critical-low": "bg-orange-400",
  "high-high": "bg-orange-500",
  "high-medium": "bg-orange-400",
  "high-low": "bg-yellow-500",
  "medium-high": "bg-yellow-500",
  "medium-medium": "bg-yellow-400",
  "medium-low": "bg-green-500",
  "low-high": "bg-yellow-400",
  "low-medium": "bg-green-500",
  "low-low": "bg-green-400",
};

export function RiskHeatmap({ risks }: Props) {
  const getRisksAt = (impact: string, prob: string) =>
    risks.filter((r) => r.impact === impact && r.probability === prob);

  return (
    <div className="bg-bg-card border border-slate-700 rounded-2xl p-6 mb-4">
      <h3 className="text-sm font-semibold text-white mb-4">Risk Heatmap</h3>
      <div className="flex gap-4">
        <div className="flex flex-col justify-around text-xs text-slate-500 text-right pr-2 py-4" style={{ minWidth: 56 }}>
          {IMPACT_ORDER.map((i) => <span key={i} className="capitalize">{i}</span>)}
        </div>
        <div className="flex-1">
          <div className="grid gap-1.5" style={{ gridTemplateColumns: `repeat(${PROB_ORDER.length}, 1fr)` }}>
            {IMPACT_ORDER.map((impact) =>
              PROB_ORDER.map((prob) => {
                const cellRisks = getRisksAt(impact, prob);
                const cellKey = `${impact}-${prob}`;
                const baseColor = CELL_COLOR[cellKey] ?? "bg-slate-800";
                return (
                  <div
                    key={cellKey}
                    className={cn(
                      "rounded-lg p-2 min-h-[60px] flex flex-col gap-1",
                      cellRisks.length > 0 ? `${baseColor}/80` : "bg-slate-800/30"
                    )}
                    title={`Impact: ${impact}, Probability: ${prob}`}
                  >
                    {cellRisks.map((r, i) => (
                      <span key={i} className="text-xs text-white/90 leading-tight">{r.risk_name}</span>
                    ))}
                  </div>
                );
              })
            )}
          </div>
          <div className="grid gap-1.5 mt-1.5" style={{ gridTemplateColumns: `repeat(${PROB_ORDER.length}, 1fr)` }}>
            {PROB_ORDER.map((p) => <span key={p} className="text-xs text-slate-500 text-center capitalize">{p} prob.</span>)}
          </div>
        </div>
      </div>
      <div className="flex items-center gap-4 mt-3 text-xs text-slate-500">
        <span>↑ Impact severity</span>
        <span>→ Probability</span>
        <div className="flex gap-2 ml-auto">
          <span className="flex items-center gap-1"><span className="w-3 h-3 rounded bg-red-500" />Critical</span>
          <span className="flex items-center gap-1"><span className="w-3 h-3 rounded bg-orange-400" />High</span>
          <span className="flex items-center gap-1"><span className="w-3 h-3 rounded bg-yellow-400" />Medium</span>
          <span className="flex items-center gap-1"><span className="w-3 h-3 rounded bg-green-400" />Low</span>
        </div>
      </div>
    </div>
  );
}
