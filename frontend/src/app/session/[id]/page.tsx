"use client";

import { useEffect, useRef, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { createBoardroomSSE } from "@/lib/sse";
import { api } from "@/lib/api";
import type { SSEEvent, FinalReport } from "@/lib/types";
import { cn, getDecisionColor, getDecisionBg, getRoundLabel } from "@/lib/utils";
import { RoundIndicator } from "@/components/boardroom/RoundIndicator";
import { AgentCard } from "@/components/boardroom/AgentCard";
import { DebateTimeline } from "@/components/boardroom/DebateTimeline";
import { VotingDashboard } from "@/components/boardroom/VotingDashboard";

interface AgentStatus {
  name: string;
  status: "waiting" | "thinking" | "done";
  stance?: string;
  confidence?: number;
  vote?: string;
}

const AGENT_LIST = ["CEO", "CTO", "CFO", "CPO", "CMO", "VC", "Legal", "Operations", "Risk", "Moderator"];

export default function BoardroomPage() {
  const { id: sessionId } = useParams<{ id: string }>();
  const router = useRouter();

  const [currentRound, setCurrentRound] = useState(0);
  const [roundLabel, setRoundLabel] = useState("Initializing…");
  const [events, setEvents] = useState<SSEEvent[]>([]);
  const [agents, setAgents] = useState<Record<string, AgentStatus>>({});
  const [votes, setVotes] = useState<Record<string, { vote: string; confidence: number }>>({});
  const [finalReport, setFinalReport] = useState<FinalReport | null>(null);
  const [isDone, setIsDone] = useState(false);
  const [error, setError] = useState("");
  const [status, setStatus] = useState("Connecting to boardroom…");
  const [startTime] = useState(Date.now());
  const [elapsed, setElapsed] = useState("0:00");

  const bottomRef = useRef<HTMLDivElement>(null);

  // Elapsed timer
  useEffect(() => {
    if (isDone) return;
    const id = setInterval(() => {
      const s = Math.floor((Date.now() - startTime) / 1000);
      setElapsed(`${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`);
    }, 1000);
    return () => clearInterval(id);
  }, [isDone, startTime]);

  useEffect(() => {
    if (!sessionId) return;
    const sse = createBoardroomSSE(api.getStreamUrl(sessionId));

    sse
      .on("status", (e) => setStatus(e.message ?? "Processing…"))
      .on("idea_processed", (e) => { setStatus("Idea structured · assembling board…"); addEvent(e); })
      .on("agent_start", (e) => {
        const n = e.agent ?? "";
        setAgents((p) => ({ ...p, [n]: { name: n, status: "thinking" } }));
        addEvent(e);
      })
      .on("agent_complete", (e) => {
        const n = e.agent ?? "";
        const a = e.analysis ?? {} as Record<string, unknown>;
        setAgents((p) => ({ ...p, [n]: { name: n, status: "done", stance: (a as Record<string,unknown>).stance as string, confidence: (a as Record<string,unknown>).confidence_score as number } }));
        addEvent(e);
      })
      .on("round_complete", (e) => { setCurrentRound(e.round ?? 0); setRoundLabel(e.label ?? getRoundLabel(e.round ?? 0)); addEvent(e); })
      .on("cross_exam_message", (e) => addEvent(e))
      .on("vote_cast", (e) => {
        const n = e.agent ?? "";
        setVotes((p) => ({ ...p, [n]: { vote: e.vote ?? "CONDITIONAL", confidence: e.confidence ?? 50 } }));
        setAgents((p) => ({ ...p, [n]: { ...p[n], vote: e.vote } }));
        addEvent(e);
      })
      .on("final_report", (e) => { if (e.report) setFinalReport(e.report as unknown as FinalReport); addEvent(e); })
      .on("done", () => { setIsDone(true); setStatus("Analysis complete"); setCurrentRound(4); })
      .on("error", (e) => setError(e.message ?? "Unknown error"))
      .connect();

    return () => sse.disconnect();
  }, [sessionId]);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [events]);

  function addEvent(event: SSEEvent) { setEvents((p) => [...p, event]); }

  const decision = finalReport?.investment_decision ?? finalReport?.scorecard?.investment_decision;
  const score = finalReport?.scorecard?.weighted_score;
  const voteCount = Object.values(votes).reduce(
    (acc, v) => { acc[v.vote] = (acc[v.vote] || 0) + 1; return acc; },
    {} as Record<string, number>
  );
  const doneAgents = Object.values(agents).filter((a) => a.status === "done").length;
  const thinkingAgents = Object.values(agents).filter((a) => a.status === "thinking").length;

  return (
    <div className="h-[calc(100vh-56px)] flex flex-col overflow-hidden">

      {/* ── Top status bar ────────────────────────────────────── */}
      <div className="flex-shrink-0 border-b border-white/5 bg-bg-card/60 glass px-6 py-3 flex items-center justify-between gap-4 flex-wrap">
        <div className="flex items-center gap-4 min-w-0">
          <div>
            <p className="text-xs text-slate-500 font-mono">Session</p>
            <p className="text-xs text-slate-400 font-mono truncate max-w-[160px]">{sessionId?.slice(0, 16)}…</p>
          </div>
          <div className="w-px h-8 bg-slate-800" />
          <div>
            <p className="text-xs text-slate-500">Round</p>
            <p className="text-sm font-semibold text-white">{currentRound > 0 ? `${currentRound}/4` : "—"}</p>
          </div>
          <div className="w-px h-8 bg-slate-800" />
          <div>
            <p className="text-xs text-slate-500">Agents</p>
            <p className="text-sm font-semibold text-white">{doneAgents}/10 done</p>
          </div>
          {!isDone && (
            <>
              <div className="w-px h-8 bg-slate-800" />
              <div>
                <p className="text-xs text-slate-500">Elapsed</p>
                <p className="text-sm font-semibold text-white font-mono">{elapsed}</p>
              </div>
            </>
          )}
        </div>

        <div className="flex items-center gap-3">
          {!isDone && (
            <div className="flex items-center gap-2 text-xs text-slate-400 bg-white/5 px-3 py-1.5 rounded-full border border-white/5">
              {thinkingAgents > 0
                ? <><span className="w-1.5 h-1.5 rounded-full bg-accent animate-pulse" />{status}</>
                : <><span className="w-1.5 h-1.5 rounded-full bg-yellow-400 animate-pulse" />{status}</>
              }
            </div>
          )}
          {isDone && decision && (
            <div className={cn("px-4 py-1.5 rounded-full border text-xs font-bold tracking-wide", getDecisionBg(decision))}>
              <span className={getDecisionColor(decision)}>
                {decision === "FUND" ? "✓" : decision === "REJECT" ? "✕" : "◎"} {decision}
              </span>
              {score !== undefined && <span className="text-slate-400 ml-2 font-normal">{score.toFixed(0)}/100</span>}
            </div>
          )}
          {isDone && (
            <button
              onClick={() => router.push(`/session/${sessionId}/report`)}
              className="bg-accent hover:bg-accent-dark text-white px-4 py-1.5 rounded-full text-xs font-semibold transition-colors"
            >
              View Full Report →
            </button>
          )}
        </div>
      </div>

      {/* ── Round stepper ─────────────────────────────────────── */}
      <div className="flex-shrink-0 px-6 py-3 border-b border-white/5">
        <RoundIndicator currentRound={currentRound} roundLabel={roundLabel} />
      </div>

      {/* ── Main 3-column area ────────────────────────────────── */}
      <div className="flex-1 flex overflow-hidden">

        {/* LEFT — Agents sidebar (sticky scroll) */}
        <aside className="flex-shrink-0 w-56 xl:w-64 border-r border-white/5 flex flex-col overflow-hidden">
          <div className="px-4 py-3 border-b border-white/5">
            <p className="section-label">Board Members</p>
          </div>
          <div className="flex-1 overflow-y-auto px-3 py-3 space-y-1.5">
            {AGENT_LIST.map((name) => (
              <AgentCard
                key={name}
                name={name}
                status={agents[name]?.status ?? "waiting"}
                stance={agents[name]?.stance}
                confidence={agents[name]?.confidence}
                vote={agents[name]?.vote ?? votes[name]?.vote}
              />
            ))}
          </div>
        </aside>

        {/* CENTER — Debate feed */}
        <div className="flex-1 flex flex-col overflow-hidden">
          <div className="flex items-center justify-between px-5 py-3 border-b border-white/5">
            <p className="section-label">Live Boardroom Feed</p>
            <span className="text-xs text-slate-600 font-mono">{events.filter(e => e.type !== "heartbeat").length} events</span>
          </div>
          <div className="flex-1 overflow-y-auto px-5 py-4 space-y-2">
            {error && (
              <div className="bg-red-500/10 border border-red-500/20 text-red-400 rounded-lg px-4 py-3 text-xs mb-2">
                ⚠ {error}
              </div>
            )}
            <DebateTimeline events={events} />
            <div ref={bottomRef} />
          </div>
        </div>

        {/* RIGHT — Vote tally panel (appears when voting starts) */}
        {Object.keys(votes).length > 0 && (
          <aside className="flex-shrink-0 w-56 xl:w-64 border-l border-white/5 flex flex-col overflow-hidden">
            <div className="px-4 py-3 border-b border-white/5">
              <p className="section-label">Vote Tally</p>
            </div>
            <div className="flex-1 overflow-y-auto px-3 py-3">
              <VotingDashboard votes={votes} voteCount={voteCount} />
            </div>
          </aside>
        )}
      </div>
    </div>
  );
}
