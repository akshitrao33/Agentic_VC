// Mirrors backend Pydantic models

export type Stage = "idea" | "mvp" | "seed" | "series_a";
export type Stance = "bullish" | "bearish" | "neutral";
export type VoteType = "FUND" | "REJECT" | "CONDITIONAL";
export type RiskLevel = "low" | "medium" | "high" | "critical";
export type InvestmentDecision = "FUND" | "REJECT" | "CONDITIONAL";

export interface StartupInput {
  idea_text: string;
  industry?: string;
  target_market?: string;
  budget_usd?: number;
  timeline_months?: number;
  team_size?: number;
  business_model?: string;
  stage?: Stage;
}

export interface AgentAnalysis {
  agent_name: string;
  round_num: number;
  summary: string;
  key_findings: string[];
  concerns: string[];
  confidence_score: number;
  stance: Stance;
  structured_data: Record<string, unknown>;
  _parse_error?: boolean;
}

export interface CrossExamMessage {
  from_agent: string;
  to_agent: string;
  message_type: "challenge" | "response";
  content: string;
  round_num: number;
}

export interface AgentVote {
  vote: VoteType;
  confidence: number;
  conditions?: string;
  reasoning: string;
}

export interface YearlyRevenue {
  year: number;
  revenue: number;
  customers: number;
  mrr: number;
}

export interface CostBreakdown {
  engineering: number;
  infrastructure: number;
  marketing: number;
  operations: number;
  legal: number;
  total: number;
}

export interface FinancialModel {
  revenue_projections: YearlyRevenue[];
  cost_breakdown: CostBreakdown;
  burn_rate_monthly: number;
  runway_months: number;
  cac: number;
  ltv: number;
  ltv_cac_ratio: number;
  gross_margin_pct: number;
  break_even_month?: number;
  best_case_revenue_y3: number;
  base_case_revenue_y3: number;
  worst_case_revenue_y3: number;
  monte_carlo_median?: number;
  monte_carlo_p10?: number;
  monte_carlo_p90?: number;
}

export interface Competitor {
  name: string;
  description: string;
  funding?: string;
  strengths: string[];
  weaknesses: string[];
}

export interface SwotAnalysis {
  strengths: string[];
  weaknesses: string[];
  opportunities: string[];
  threats: string[];
}

export interface CompetitorAnalysis {
  competitors: Competitor[];
  swot: SwotAnalysis;
  market_gap: string;
  positioning_recommendation: string;
  tam_estimate: string;
}

export interface RoadmapPhase {
  phase: string;
  months: string;
  milestones: string[];
  hiring_needs: string[];
}

export interface ProductRoadmap {
  mvp_features: string[];
  phase2_features: string[];
  phase3_features: string[];
  phases: RoadmapPhase[];
  total_timeline_months: number;
}

export interface RiskItem {
  risk_name: string;
  probability: "low" | "medium" | "high";
  impact: "low" | "medium" | "high" | "critical";
  mitigation: string;
  is_fatal?: boolean;
}

export interface StartupScorecard {
  market_size: number;
  product_viability: number;
  tech_feasibility: number;
  financial_strength: number;
  competitive_advantage: number;
  execution_risk: number;
  team_assumptions: number;
  weighted_score: number;
  risk_level: RiskLevel;
  investment_decision: InvestmentDecision;
  vote_tally?: { FUND: number; REJECT: number; CONDITIONAL: number };
  conditions?: string;
  executive_summary?: string;
  key_strengths?: string[];
  key_concerns?: string[];
  next_steps?: string[];
}

export interface FinalReport {
  session_id: string;
  startup_idea: string;
  structured_idea: Record<string, unknown>;
  scorecard: StartupScorecard;
  financial_model: FinancialModel;
  competitor_analysis: CompetitorAnalysis;
  roadmap: ProductRoadmap;
  risk_matrix: { risks: RiskItem[]; overall_risk_level: string; top_risk: string };
  agent_analyses: Record<string, { round1: AgentAnalysis }>;
  votes: Record<string, AgentVote>;
  vote_tally: { FUND: number; REJECT: number; CONDITIONAL: number };
  executive_summary: string;
  investment_decision: InvestmentDecision;
  key_strengths: string[];
  key_concerns: string[];
  next_steps: string[];
  created_at: string;
}

// SSE Event types
export type SSEEventType =
  | "status"
  | "idea_processed"
  | "agent_start"
  | "agent_thinking"
  | "agent_complete"
  | "round_complete"
  | "cross_exam_message"
  | "vote_cast"
  | "final_report"
  | "done"
  | "error"
  | "heartbeat";

export interface SSEEvent {
  type: SSEEventType;
  timestamp?: string;
  agent?: string;
  round?: number;
  content?: string;
  analysis?: AgentAnalysis;
  from_agent?: string;
  to_agent?: string;
  message_type?: string;
  vote?: VoteType;
  confidence?: number;
  conditions?: string;
  report?: FinalReport;
  message?: string;
  label?: string;
  structured_idea?: Record<string, unknown>;
  phase?: string;
}

export interface SessionSummary {
  id: string;
  startup_idea: string;
  investment_decision: string;
  weighted_score?: number;
  status: string;
  created_at: string;
}

export const AGENT_COLORS: Record<string, string> = {
  CEO: "#6366F1",
  CTO: "#A855F7",
  CFO: "#10B981",
  CPO: "#F59E0B",
  CMO: "#EC4899",
  VC: "#EAB308",
  Legal: "#64748B",
  Operations: "#0EA5E9",
  Risk: "#EF4444",
  Moderator: "#8B5CF6",
};

export const ROUND_LABELS: Record<number, string> = {
  1: "Independent Analysis",
  2: "Cross-Examination",
  3: "Voting Phase",
  4: "Moderator Synthesis",
};
