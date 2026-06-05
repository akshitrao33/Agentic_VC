"use client";

import { cn } from "@/lib/utils";
import { AGENT_COLORS } from "@/lib/types";

interface Props {
  votes: Record<string, { vote: string; confidence: number }>;
  voteCount: Record<string, number>;
}

export function VotingDashboard({ votes, voteCount }: Props) {
  const total = Object.values(votes).length;
  const fund = voteCount["FUND"] ?? 0;
  const reject = voteCount["REJECT"] ?? 0;
  const conditional = voteCount["CONDITIONAL"] ?? 0;

  const leadingDecision = fund > reject && fund > conditional ? "FUND"
    : reject > fund && reject > conditional ? "REJECT"
    : conditional > 0 ? "CONDITIONAL" : null;

  return (
    <div className="bg-bg-card border border-slate-700 rounded-2xl p-5">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-sm font-semibold text-slate-300">Live Vote Count</h3>
        <span className="text-xs text-slate-500">{total}/9 votes cast</span>
      </div>

      {/* Bar chart */}
      <div className="space-y-2 mb-4">
        {[
          { label: "FUND", count: fund, color: "bg-green-500" },
          { label: "REJECT", count: reject, color: "bg-red-500" },
          { label: "CONDITIONAL", count: conditional, color: "bg-yellow-500" },
        ].map(({ label, count, color }) => (
          <div key={label} className="flex items-center gap-3">
            <span className="text-xs w-20 text-slate-400">{label}</span>
            <div className="flex-1 bg-slate-800 rounded-full h-2 overflow-hidden">
              <div
                className={cn("h-full rounded-full transition-all duration-500", color)}
                style={{ width: total > 0 ? `${(count / 9) * 100}%` : "0%" }}
              />
            </div>
            <span className="text-xs font-bold text-white w-4 text-right">{count}</span>
          </div>
        ))}
      </div>

      {/* Individual votes */}
      <div className="flex flex-wrap gap-2">
        {Object.entries(votes).map(([agent, { vote }]) => {
          const color = AGENT_COLORS[agent] ?? "#6366F1";
          return (
            <div key={agent} className="flex items-center gap-1.5 px-2 py-1 rounded-lg bg-bg-dark border border-slate-800">
              <span className="text-xs font-medium" style={{ color }}>{agent}</span>
              <span className={cn("text-xs font-bold",
                vote === "FUND" ? "text-green-400" :
                vote === "REJECT" ? "text-red-400" : "text-yellow-400"
              )}>
                {vote === "FUND" ? "✓" : vote === "REJECT" ? "✕" : "◎"}
              </span>
            </div>
          );
        })}
      </div>

      {leadingDecision && (
        <div className={cn("mt-3 text-center text-xs font-semibold py-2 rounded-lg",
          leadingDecision === "FUND" ? "bg-green-500/10 text-green-400" :
          leadingDecision === "REJECT" ? "bg-red-500/10 text-red-400" :
          "bg-yellow-500/10 text-yellow-400"
        )}>
          Leading: {leadingDecision}
        </div>
      )}
    </div>
  );
}
