"use client";

import { cn } from "@/lib/utils";
import { AGENT_COLORS } from "@/lib/types";

const AGENT_EMOJIS: Record<string, string> = {
  CEO: "👔", CTO: "💻", CFO: "📊", CPO: "🎯", CMO: "📣",
  VC: "💰", Legal: "⚖️", Operations: "⚙️", Risk: "🔴", Moderator: "🎙️",
};

const VOTE_STYLE: Record<string, string> = {
  FUND: "vote-fund",
  REJECT: "vote-reject",
  CONDITIONAL: "vote-conditional",
};

interface Props {
  name: string;
  status: "waiting" | "thinking" | "done";
  stance?: string;
  confidence?: number;
  vote?: string;
}

export function AgentCard({ name, status, stance, confidence, vote }: Props) {
  const color = AGENT_COLORS[name] ?? "#6366F1";

  return (
    <div
      className={cn(
        "bg-bg-card border rounded-xl p-3 flex items-center gap-3 transition-all duration-300 card-glow",
        status === "thinking" ? "border-opacity-80 shadow-lg" : "border-slate-700/60",
      )}
      style={{ borderLeftColor: color, borderLeftWidth: "3px" }}
    >
      {/* Avatar */}
      <div className="relative flex-shrink-0">
        <div
          className="w-10 h-10 rounded-full flex items-center justify-center text-lg"
          style={{ background: `${color}20` }}
        >
          {AGENT_EMOJIS[name] ?? "🤖"}
        </div>
        {status === "thinking" && (
          <span className="absolute -top-0.5 -right-0.5 w-3 h-3 rounded-full bg-accent animate-pulse" />
        )}
        {status === "done" && (
          <span className="absolute -top-0.5 -right-0.5 w-3 h-3 rounded-full bg-green-500" />
        )}
      </div>

      {/* Info */}
      <div className="flex-1 min-w-0">
        <p className="text-sm font-semibold text-white truncate">{name}</p>
        <p className="text-xs text-slate-500 truncate">
          {status === "thinking" ? "Analyzing..." : status === "done" ? (stance ?? "—") : "Waiting"}
        </p>
      </div>

      {/* Right side */}
      <div className="flex flex-col items-end gap-1 flex-shrink-0">
        {confidence !== undefined && status === "done" && (
          <span className="text-xs text-slate-400 font-mono">{confidence}%</span>
        )}
        {vote && (
          <span className={cn("text-xs px-2 py-0.5 rounded-full font-medium", VOTE_STYLE[vote] ?? "bg-slate-700 text-slate-300")}>
            {vote}
          </span>
        )}
      </div>
    </div>
  );
}
