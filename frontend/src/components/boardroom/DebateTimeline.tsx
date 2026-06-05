"use client";

import { AGENT_COLORS } from "@/lib/types";
import type { SSEEvent } from "@/lib/types";
import { cn } from "@/lib/utils";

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
  events: SSEEvent[];
}

export function DebateTimeline({ events }: Props) {
  if (events.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center h-40 text-slate-600">
        <div className="w-6 h-6 border-2 border-slate-700 border-t-accent rounded-full animate-spin mb-3" />
        <p className="text-sm">Waiting for boardroom to assemble...</p>
      </div>
    );
  }

  return (
    <div className="space-y-2">
      {events.map((event, idx) => {
        if (event.type === "heartbeat") return null;

        if (event.type === "round_complete" || event.type === "status") {
          return (
            <div key={idx} className="flex items-center gap-3 py-1">
              <div className="h-px flex-1 bg-slate-700/50" />
              <span className="text-xs text-slate-500 px-2">{event.label ?? event.message ?? `Round ${event.round}`}</span>
              <div className="h-px flex-1 bg-slate-700/50" />
            </div>
          );
        }

        if (event.type === "agent_start") {
          const color = AGENT_COLORS[event.agent ?? ""] ?? "#6366F1";
          return (
            <div key={idx} className="flex items-center gap-2 py-0.5 agent-message">
              <span className="text-base">{AGENT_EMOJIS[event.agent ?? ""] ?? "🤖"}</span>
              <span className="text-xs" style={{ color }}>{event.agent}</span>
              <span className="text-xs text-slate-600">is analyzing...</span>
            </div>
          );
        }

        if (event.type === "agent_complete") {
          const color = AGENT_COLORS[event.agent ?? ""] ?? "#6366F1";
          const analysis = event.analysis ?? ({} as Record<string, unknown>);
          return (
            <div key={idx} className="agent-message bg-bg-dark/50 rounded-xl p-3 border border-slate-800">
              <div className="flex items-center gap-2 mb-2">
                <span className="text-base">{AGENT_EMOJIS[event.agent ?? ""] ?? "🤖"}</span>
                <span className="text-sm font-semibold" style={{ color }}>{event.agent}</span>
                <span className="text-xs text-slate-500">Round {event.round}</span>
                {analysis.confidence_score !== undefined && (
                  <span className="text-xs text-slate-600 ml-auto font-mono">{analysis.confidence_score as number}% confidence</span>
                )}
              </div>
              <p className="text-sm text-slate-300 leading-relaxed">{analysis.summary as string}</p>
              {(analysis.key_findings as string[] ?? []).length > 0 && (
                <div className="mt-2 space-y-1">
                  {(analysis.key_findings as string[]).slice(0, 2).map((f, i) => (
                    <p key={i} className="text-xs text-slate-400 flex gap-1"><span style={{ color }}>›</span>{f}</p>
                  ))}
                </div>
              )}
            </div>
          );
        }

        if (event.type === "cross_exam_message") {
          const fromColor = AGENT_COLORS[event.from_agent ?? ""] ?? "#6366F1";
          const toColor = AGENT_COLORS[event.to_agent ?? ""] ?? "#6366F1";
          const isChallenge = event.message_type === "challenge";
          return (
            <div key={idx} className="agent-message pl-4 border-l-2 border-slate-700">
              <div className="flex items-center gap-1.5 mb-1">
                <span className="text-xs font-medium" style={{ color: fromColor }}>{event.from_agent}</span>
                <span className="text-xs text-slate-600">{isChallenge ? "challenges" : "responds to"}</span>
                <span className="text-xs font-medium" style={{ color: toColor }}>{event.to_agent}</span>
                {isChallenge && <span className="text-xs text-orange-400 ml-1">⚡</span>}
              </div>
              <p className="text-sm text-slate-400 leading-relaxed">{event.content}</p>
            </div>
          );
        }

        if (event.type === "vote_cast") {
          const color = AGENT_COLORS[event.agent ?? ""] ?? "#6366F1";
          return (
            <div key={idx} className="agent-message flex items-center gap-3 py-1">
              <span className="text-sm font-medium" style={{ color }}>{event.agent}</span>
              <span className="text-slate-600 text-xs">votes</span>
              <span className={cn("text-xs px-2 py-0.5 rounded-full font-bold", VOTE_STYLE[event.vote ?? ""] ?? "")}>
                {event.vote}
              </span>
              <span className="text-xs text-slate-600 font-mono">{event.confidence}% confidence</span>
            </div>
          );
        }

        if (event.type === "idea_processed") {
          return (
            <div key={idx} className="agent-message bg-accent/5 border border-accent/20 rounded-xl p-3 text-sm text-slate-300">
              ✓ Startup idea structured and ready for boardroom evaluation
            </div>
          );
        }

        if (event.type === "final_report") {
          return (
            <div key={idx} className="agent-message bg-green-500/10 border border-green-500/20 rounded-xl p-3 text-sm text-green-400 font-medium">
              ✓ Boardroom analysis complete — final report generated
            </div>
          );
        }

        if (event.type === "error") {
          return (
            <div key={idx} className="text-red-400 text-sm bg-red-500/10 border border-red-500/20 rounded-xl p-3">
              ⚠ {event.message}
            </div>
          );
        }

        return null;
      })}
    </div>
  );
}
