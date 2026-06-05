import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function formatCurrency(value: number, compact = false): string {
  if (compact) {
    if (value >= 1_000_000) return `$${(value / 1_000_000).toFixed(1)}M`;
    if (value >= 1_000) return `$${(value / 1_000).toFixed(0)}K`;
    return `$${value.toFixed(0)}`;
  }
  return new Intl.NumberFormat("en-US", {
    style: "currency",
    currency: "USD",
    maximumFractionDigits: 0,
  }).format(value);
}

export function formatNumber(value: number): string {
  if (value >= 1_000_000) return `${(value / 1_000_000).toFixed(1)}M`;
  if (value >= 1_000) return `${(value / 1_000).toFixed(0)}K`;
  return value.toFixed(0);
}

export function getDecisionColor(decision: string): string {
  switch (decision) {
    case "FUND": return "text-green-400";
    case "REJECT": return "text-red-400";
    case "CONDITIONAL": return "text-yellow-400";
    default: return "text-slate-400";
  }
}

export function getDecisionBg(decision: string): string {
  switch (decision) {
    case "FUND": return "bg-green-500/10 border-green-500/30";
    case "REJECT": return "bg-red-500/10 border-red-500/30";
    case "CONDITIONAL": return "bg-yellow-500/10 border-yellow-500/30";
    default: return "bg-slate-500/10 border-slate-500/30";
  }
}

export function getRiskColor(level: string): string {
  switch (level) {
    case "low": return "text-green-400";
    case "medium": return "text-yellow-400";
    case "high": return "text-orange-400";
    case "critical": return "text-red-400";
    default: return "text-slate-400";
  }
}

export function getScoreColor(score: number): string {
  if (score >= 70) return "text-green-400";
  if (score >= 50) return "text-yellow-400";
  return "text-red-400";
}

export function getAgentEmoji(agent: string): string {
  const map: Record<string, string> = {
    CEO: "👔", CTO: "💻", CFO: "📊", CPO: "🎯", CMO: "📣",
    VC: "💰", Legal: "⚖️", Operations: "⚙️", Risk: "🔴", Moderator: "🎙️",
  };
  return map[agent] ?? "🤖";
}

export function getRoundLabel(round: number): string {
  const labels: Record<number, string> = {
    1: "Independent Analysis",
    2: "Cross-Examination",
    3: "Voting Phase",
    4: "Moderator Synthesis",
  };
  return labels[round] ?? `Round ${round}`;
}
