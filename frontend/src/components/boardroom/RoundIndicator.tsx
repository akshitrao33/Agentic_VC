"use client";

import { cn } from "@/lib/utils";

const ROUNDS = [
  { num: 1, label: "Analysis" },
  { num: 2, label: "Debate" },
  { num: 3, label: "Voting" },
  { num: 4, label: "Synthesis" },
];

interface Props {
  currentRound: number;
  roundLabel: string;
}

export function RoundIndicator({ currentRound, roundLabel }: Props) {
  return (
    <div className="bg-bg-card border border-slate-700 rounded-2xl p-4">
      <div className="flex items-center justify-between mb-3">
        <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider">Debate Progress</span>
        <span className="text-xs text-accent font-medium">{roundLabel}</span>
      </div>
      <div className="flex items-center gap-1">
        {ROUNDS.map((r, i) => (
          <div key={r.num} className="flex items-center flex-1">
            <div className="flex flex-col items-center flex-1">
              <div
                className={cn(
                  "w-7 h-7 rounded-full flex items-center justify-center text-xs font-bold transition-all",
                  currentRound > r.num
                    ? "bg-accent text-white"
                    : currentRound === r.num
                    ? "bg-accent/20 border-2 border-accent text-accent animate-pulse-slow"
                    : "bg-slate-800 text-slate-600 border border-slate-700",
                )}
              >
                {currentRound > r.num ? "✓" : r.num}
              </div>
              <span className={cn("text-xs mt-1 hidden sm:block",
                currentRound >= r.num ? "text-slate-300" : "text-slate-600"
              )}>
                {r.label}
              </span>
            </div>
            {i < ROUNDS.length - 1 && (
              <div className={cn("h-0.5 flex-1 mx-1", currentRound > r.num ? "bg-accent" : "bg-slate-700")} />
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
