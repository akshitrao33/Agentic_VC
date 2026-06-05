"use client";

import { cn } from "@/lib/utils";
import type { StartupScorecard } from "@/lib/types";

const DIMENSIONS = [
  { key: "market_size", label: "Market Size", weight: "20%" },
  { key: "product_viability", label: "Product Viability", weight: "20%" },
  { key: "tech_feasibility", label: "Technical Feasibility", weight: "15%" },
  { key: "financial_strength", label: "Financial Strength", weight: "15%" },
  { key: "competitive_advantage", label: "Competitive Advantage", weight: "10%" },
  { key: "execution_risk", label: "Execution Risk", weight: "10%" },
  { key: "team_assumptions", label: "Team Assumptions", weight: "10%" },
] as const;

function scoreColor(score: number): string {
  if (score >= 7) return "text-green-400";
  if (score >= 5) return "text-yellow-400";
  return "text-red-400";
}

function barColor(score: number): string {
  if (score >= 7) return "bg-green-500";
  if (score >= 5) return "bg-yellow-500";
  return "bg-red-500";
}

interface Props {
  scorecard: StartupScorecard | undefined | null;
}

export function Scorecard({ scorecard }: Props) {
  if (!scorecard) return (
    <div className="bg-bg-card border border-slate-800 rounded-2xl p-6 flex items-center justify-center h-40 text-slate-600 text-sm">
      Scorecard not available yet
    </div>
  );

  return (
    <div className="bg-bg-card border border-slate-700 rounded-2xl p-6">
      <div className="flex items-center justify-between mb-6">
        <h3 className="text-lg font-semibold text-white">Investment Scorecard</h3>
        <div className="text-right">
          <p className="text-3xl font-bold text-white">{(scorecard.weighted_score ?? 0).toFixed(0)}</p>
          <p className="text-xs text-slate-500">/ 100</p>
        </div>
      </div>
      <div className="space-y-4">
        {DIMENSIONS.map(({ key, label, weight }) => {
          const score = (scorecard[key] as number) ?? 0;
          return (
            <div key={key}>
              <div className="flex items-center justify-between mb-1.5">
                <div className="flex items-center gap-2">
                  <span className="text-sm text-slate-300">{label}</span>
                  <span className="text-xs text-slate-600">({weight})</span>
                </div>
                <span className={cn("text-sm font-bold", scoreColor(score))}>{score.toFixed(1)}/10</span>
              </div>
              <div className="w-full bg-slate-800 rounded-full h-1.5">
                <div
                  className={cn("h-1.5 rounded-full transition-all duration-700", barColor(score))}
                  style={{ width: `${(score / 10) * 100}%` }}
                />
              </div>
            </div>
          );
        })}
      </div>
      <div className="mt-6 pt-4 border-t border-slate-700 flex items-center justify-between">
        <div>
          <p className="text-xs text-slate-500">Risk Level</p>
          <p className={cn("text-sm font-semibold capitalize",
            scorecard.risk_level === "critical" ? "text-red-400" :
            scorecard.risk_level === "high" ? "text-orange-400" :
            scorecard.risk_level === "medium" ? "text-yellow-400" : "text-green-400"
          )}>{scorecard.risk_level ?? "medium"}</p>
        </div>
        <div className="text-right">
          <p className="text-xs text-slate-500">Weighted Score</p>
          <p className={cn("text-xl font-bold",
            (scorecard.weighted_score ?? 0) >= 70 ? "text-green-400" :
            (scorecard.weighted_score ?? 0) >= 50 ? "text-yellow-400" : "text-red-400"
          )}>{(scorecard.weighted_score ?? 0).toFixed(1)}/100</p>
        </div>
      </div>
    </div>
  );
}
