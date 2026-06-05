"""
Central state definitions for the ASVS LangGraph boardroom engine.
BoardroomState is the shared mutable context that flows through all graph nodes.
All other models are Pydantic schemas used for API I/O and structured agent outputs.
"""

from __future__ import annotations
import operator
from typing import Annotated, Any, Optional
from typing_extensions import TypedDict
from pydantic import BaseModel, Field
from datetime import datetime


# ── API Input Models ──────────────────────────────────────────────────────────

class StartupInput(BaseModel):
    idea_text: str = Field(..., description="The core startup idea (required)")
    industry: Optional[str] = None
    target_market: Optional[str] = None
    budget_usd: Optional[float] = None
    timeline_months: Optional[int] = None
    team_size: Optional[int] = None
    business_model: Optional[str] = None
    stage: Optional[str] = "idea"  # idea | mvp | seed | series_a


class ScenarioParams(BaseModel):
    marketing_budget_multiplier: float = 1.0
    pricing_multiplier: float = 1.0
    market_growth_rate: float = 0.15
    competitor_entered: bool = False
    team_size_change: int = 0
    custom_assumption: Optional[str] = None


# ── Processed Idea ────────────────────────────────────────────────────────────

class StructuredIdea(BaseModel):
    problem: str
    solution: str
    market: str
    revenue_model: str
    customer_segment: str
    key_assumptions: list[str]
    initial_risks: list[str]
    industry: str
    stage: str


# ── Per-Agent Output Schemas ──────────────────────────────────────────────────

class CrossExamTarget(BaseModel):
    target_agent: str
    question: str
    challenged_claim: str


class AgentAnalysis(BaseModel):
    agent_name: str
    round_num: int
    summary: str
    key_findings: list[str]
    concerns: list[str]
    questions_for_others: list[CrossExamTarget] = []
    confidence_score: int = Field(ge=0, le=100)
    stance: str  # bullish | bearish | neutral
    structured_data: dict[str, Any] = {}


class CrossExamMessage(BaseModel):
    from_agent: str
    to_agent: str
    message_type: str  # challenge | response
    content: str
    round_num: int = 2


class AgentDefense(BaseModel):
    agent_name: str
    defense: str
    position_changed: bool
    revised_confidence: int


class AgentVote(BaseModel):
    agent_name: str
    vote: str  # FUND | REJECT | CONDITIONAL
    confidence: int
    conditions: Optional[str] = None
    reasoning: str


# ── Financial Model ───────────────────────────────────────────────────────────

class YearlyRevenue(BaseModel):
    year: int
    revenue: float
    customers: int
    mrr: float


class CostBreakdown(BaseModel):
    engineering: float
    infrastructure: float
    marketing: float
    operations: float
    legal: float
    total: float


class FinancialModel(BaseModel):
    revenue_projections: list[YearlyRevenue]
    cost_breakdown: CostBreakdown
    burn_rate_monthly: float
    runway_months: float
    cac: float
    ltv: float
    ltv_cac_ratio: float
    gross_margin_pct: float
    break_even_month: Optional[int]
    best_case_revenue_y3: float
    base_case_revenue_y3: float
    worst_case_revenue_y3: float
    monte_carlo_median: Optional[float] = None
    monte_carlo_p10: Optional[float] = None
    monte_carlo_p90: Optional[float] = None


# ── Market Intelligence ───────────────────────────────────────────────────────

class Competitor(BaseModel):
    name: str
    description: str
    funding: Optional[str] = None
    strengths: list[str]
    weaknesses: list[str]


class SwotAnalysis(BaseModel):
    strengths: list[str]
    weaknesses: list[str]
    opportunities: list[str]
    threats: list[str]


class CompetitorAnalysis(BaseModel):
    competitors: list[Competitor]
    swot: SwotAnalysis
    market_gap: str
    positioning_recommendation: str
    tam_estimate: str


# ── Product & Roadmap ─────────────────────────────────────────────────────────

class RoadmapPhase(BaseModel):
    phase: str
    months: str
    milestones: list[str]
    hiring_needs: list[str]


class ProductRoadmap(BaseModel):
    mvp_features: list[str]
    phase2_features: list[str]
    phase3_features: list[str]
    phases: list[RoadmapPhase]
    total_timeline_months: int


# ── Risk Matrix ───────────────────────────────────────────────────────────────

class RiskItem(BaseModel):
    name: str
    probability: str   # low | medium | high
    impact: str        # low | medium | high | critical
    mitigation: str


class RiskMatrix(BaseModel):
    risks: list[RiskItem]
    overall_risk_level: str  # low | medium | high | critical
    top_risk: str


# ── Scorecard ─────────────────────────────────────────────────────────────────

class StartupScorecard(BaseModel):
    market_size: float         # 0-10
    product_viability: float
    tech_feasibility: float
    financial_strength: float
    competitive_advantage: float
    execution_risk: float
    team_assumptions: float
    weighted_score: float      # 0-100
    risk_level: str
    investment_decision: str   # FUND | REJECT | CONDITIONAL
    investment_amount_suggested: Optional[float] = None
    conditions: Optional[str] = None


# ── Final Report ──────────────────────────────────────────────────────────────

class FinalReport(BaseModel):
    session_id: str
    startup_idea: str
    structured_idea: dict
    scorecard: dict
    financial_model: dict
    competitor_analysis: dict
    roadmap: dict
    risk_matrix: dict
    agent_analyses: dict
    votes: dict
    vote_tally: dict
    executive_summary: str
    investment_decision: str
    key_strengths: list[str]
    key_concerns: list[str]
    next_steps: list[str]
    created_at: str


# ── Streaming Events ──────────────────────────────────────────────────────────

class StreamEvent(BaseModel):
    type: str
    session_id: str
    timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat())
    data: dict[str, Any] = {}


# ── LangGraph State ───────────────────────────────────────────────────────────
# Uses TypedDict with Annotated reducers for proper LangGraph state merging.

def _merge_dicts(a: dict, b: dict) -> dict:
    if not a:
        return b or {}
    if not b:
        return a
    return {**a, **b}


def _take_latest(a: Any, b: Any) -> Any:
    return b if b is not None else a


class BoardroomState(TypedDict):
    session_id: str
    startup_input: dict
    structured_idea: dict
    current_round: Annotated[int, _take_latest]
    agent_analyses: Annotated[dict, _merge_dicts]
    cross_examinations: Annotated[list, operator.add]
    defenses: Annotated[dict, _merge_dicts]
    revised_positions: Annotated[dict, _merge_dicts]
    votes: Annotated[dict, _merge_dicts]
    scorecard: Annotated[dict, _take_latest]
    financial_model: Annotated[dict, _take_latest]
    competitor_analysis: Annotated[dict, _take_latest]
    roadmap: Annotated[dict, _take_latest]
    risk_matrix: Annotated[dict, _take_latest]
    final_report: Annotated[dict, _take_latest]
    pitch_deck_path: Annotated[str, _take_latest]
    streaming_events: Annotated[list, operator.add]
    errors: Annotated[list, operator.add]
    scenario_params: dict
    is_scenario_run: bool


def initial_state(session_id: str, startup_input: dict, scenario_params: dict = None) -> BoardroomState:
    return BoardroomState(
        session_id=session_id,
        startup_input=startup_input,
        structured_idea={},
        current_round=0,
        agent_analyses={},
        cross_examinations=[],
        defenses={},
        revised_positions={},
        votes={},
        scorecard={},
        financial_model={},
        competitor_analysis={},
        roadmap={},
        risk_matrix={},
        final_report={},
        pitch_deck_path="",
        streaming_events=[],
        errors=[],
        scenario_params=scenario_params or {},
        is_scenario_run=bool(scenario_params),
    )
