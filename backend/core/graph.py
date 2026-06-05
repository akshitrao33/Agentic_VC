"""
LangGraph boardroom orchestration engine.

Optimised 4-round structure (reduced from 6 to cut LLM calls from 44 → 25):
  1 → Independent analysis   (9 agents, semaphore=2 parallel)
  2 → Cross-examination      (3 targeted pairs → 6 calls, sequential)
  3 → Voting                 (9 agents, semaphore=2 parallel)
  4 → Moderator synthesis    (1 call)
  Output → Financial + market intel + roadmap + pitch deck

Total LLM calls: ~25  |  Expected time: ~5 min on Groq free tier
"""

from __future__ import annotations
import asyncio
import json
import logging
from datetime import datetime
from langgraph.graph import StateGraph, END

from core.state import BoardroomState, initial_state
from core.streaming import streaming_manager
from agents.ceo_agent import CEOAgent
from agents.cto_agent import CTOAgent
from agents.cfo_agent import CFOAgent
from agents.cpo_agent import CPOAgent
from agents.cmo_agent import CMOAgent
from agents.vc_agent import VCAgent
from agents.legal_agent import LegalAgent
from agents.ops_agent import OpsAgent
from agents.risk_agent import RiskAgent
from agents.moderator_agent import ModeratorAgent

logger = logging.getLogger(__name__)

EXECUTIVE_AGENTS = {
    "CEO":        CEOAgent,
    "CTO":        CTOAgent,
    "CFO":        CFOAgent,
    "CPO":        CPOAgent,
    "CMO":        CMOAgent,
    "VC":         VCAgent,
    "Legal":      LegalAgent,
    "Operations": OpsAgent,
    "Risk":       RiskAgent,
}

# 3 highest-value cross-exam pairs (cut from 5 to save 4 LLM calls)
CROSS_EXAM_PAIRS = [
    ("CFO",  "CMO"),   # financials vs marketing: CAC assumptions
    ("CTO",  "Risk"),  # technical vs risk: scalability claims
    ("CEO",  "VC"),    # strategy vs investor: market size / moat
]

# Semaphore=4: OpenRouter has no per-minute token limits — more parallelism = faster
_semaphore = asyncio.Semaphore(4)
_AGENT_TIMEOUT = 90.0  # seconds per call before giving up


async def _run_agent_safely(agent_cls, method: str, *args) -> tuple[str, dict]:
    """Run agent method with timeout and graceful fallback. Never hangs."""
    agent = agent_cls()
    async with _semaphore:
        try:
            result = await asyncio.wait_for(
                getattr(agent, method)(*args),
                timeout=_AGENT_TIMEOUT,
            )
            return agent.name, result or {}
        except asyncio.TimeoutError:
            logger.warning(f"[{agent.name}] timed out after {_AGENT_TIMEOUT}s")
            return agent.name, {
                "summary": f"{agent.name} timed out — partial data only.",
                "key_findings": ["Analysis timed out on this round"],
                "concerns": [], "confidence_score": 50, "stance": "neutral",
                "_timeout": True,
            }
        except Exception as e:
            logger.error(f"[{agent.name}] {method} error: {e}")
            return agent.name, {
                "summary": f"{agent.name} error — skipped.",
                "key_findings": [], "concerns": [str(e)[:120]],
                "confidence_score": 0, "stance": "neutral", "_error": str(e),
            }


# ── Node 0: Idea Processor ────────────────────────────────────────────────────

async def process_idea_node(state: BoardroomState) -> dict:
    from core.llm_config import get_llm
    from langchain_core.messages import SystemMessage, HumanMessage
    import re

    session_id = state["session_id"]
    raw_input  = state["startup_input"]

    await streaming_manager.emit(session_id, "status", {
        "message": "Processing startup idea...", "phase": "preprocessing"
    })

    llm = get_llm(temperature=0.2)
    schema = {
        "problem": "string", "solution": "string", "market": "string",
        "revenue_model": "string", "customer_segment": "string",
        "key_assumptions": ["string"], "initial_risks": ["string"],
        "industry": "string", "stage": "string",
    }
    prompt = (
        f"Convert this startup idea into a structured business concept.\n\n"
        f"Raw input: {json.dumps(raw_input)}\n\n"
        f"Respond ONLY with JSON:\n{json.dumps(schema, indent=2)}"
    )
    response = await asyncio.wait_for(
        llm.ainvoke([
            SystemMessage(content="You are a startup analyst. Output only valid JSON."),
            HumanMessage(content=prompt),
        ]),
        timeout=60.0,
    )

    text = response.content
    for fence in ["```json", "```"]:
        if fence in text:
            parts = text.split(fence)
            if len(parts) >= 3:
                text = parts[1].strip()
                break
    try:
        structured = json.loads(text)
    except Exception:
        match = re.search(r'\{.*\}', text, re.DOTALL)
        structured = json.loads(match.group()) if match else {}

    structured.update({
        "idea_text":        raw_input.get("idea_text", ""),
        "budget_usd":       raw_input.get("budget_usd"),
        "team_size":        raw_input.get("team_size"),
        "timeline_months":  raw_input.get("timeline_months"),
        "stage":            raw_input.get("stage", structured.get("stage", "idea")),
    })

    await streaming_manager.emit(session_id, "idea_processed", {"structured_idea": structured})
    return {"structured_idea": structured, "current_round": 1}


# ── Node 1: Round 1 — Independent Analysis ────────────────────────────────────

async def round1_analysis_node(state: BoardroomState) -> dict:
    session_id = state["session_id"]
    idea       = state["structured_idea"]

    await streaming_manager.emit_round_complete(session_id, 0, "Starting Round 1: Independent Analysis")

    tasks = []
    for agent_name, agent_cls in EXECUTIVE_AGENTS.items():
        await streaming_manager.emit_agent_start(session_id, agent_name, 1)
        tasks.append(_run_agent_safely(agent_cls, "analyze", idea, {}))

    results = await asyncio.gather(*tasks)

    agent_analyses = {}
    for name, analysis in results:
        agent_analyses[name] = {"round1": analysis}
        await streaming_manager.emit_agent_complete(session_id, name, 1, analysis)

    await streaming_manager.emit_round_complete(session_id, 1, "Round 1 Complete")
    return {"agent_analyses": agent_analyses, "current_round": 2}


# ── Node 2: Round 2 — Cross-Examination ──────────────────────────────────────

async def round2_cross_exam_node(state: BoardroomState) -> dict:
    session_id = state["session_id"]
    idea       = state["structured_idea"]
    analyses   = state["agent_analyses"]

    await streaming_manager.emit_round_complete(session_id, 1, "Starting Round 2: Cross-Examination")

    cross_exams = []

    for challenger_name, target_name in CROSS_EXAM_PAIRS:
        challenger_cls = EXECUTIVE_AGENTS.get(challenger_name)
        target_cls     = EXECUTIVE_AGENTS.get(target_name)
        if not challenger_cls or not target_cls:
            continue

        target_analysis = analyses.get(target_name, {}).get("round1", {})

        # Challenger fires
        challenger = challenger_cls()
        async with _semaphore:
            try:
                challenge = await asyncio.wait_for(
                    challenger.cross_examine(target_name, target_analysis, idea),
                    timeout=_AGENT_TIMEOUT,
                )
            except Exception as e:
                logger.warning(f"Cross-exam {challenger_name}: {e}")
                challenge = {"challenge": f"{challenger_name} raised concerns.", "question": "Please clarify."}

        challenge_text = (challenge.get("challenge", "") + " " + challenge.get("question", "")).strip()
        cross_exams.append({
            "from_agent": challenger_name, "to_agent": target_name,
            "message_type": "challenge", "content": challenge_text, "round_num": 2,
        })
        await streaming_manager.emit_cross_exam(session_id, challenger_name, target_name, challenge_text, "challenge")

        # Target responds
        target = target_cls()
        async with _semaphore:
            try:
                response = await asyncio.wait_for(
                    target.respond_to_challenge(challenger_name, challenge_text, idea),
                    timeout=_AGENT_TIMEOUT,
                )
            except Exception:
                response = {"defense": "Position maintained."}

        response_text = response.get("defense", "Position maintained.")
        cross_exams.append({
            "from_agent": target_name, "to_agent": challenger_name,
            "message_type": "response", "content": response_text, "round_num": 2,
        })
        await streaming_manager.emit_cross_exam(session_id, target_name, challenger_name, response_text, "response")

    await streaming_manager.emit_round_complete(session_id, 2, "Round 2 Complete — Debate done")
    return {"cross_examinations": cross_exams, "current_round": 3}


# ── Node 3: Round 3 — Voting ──────────────────────────────────────────────────

async def round3_voting_node(state: BoardroomState) -> dict:
    session_id = state["session_id"]
    idea       = state["structured_idea"]

    await streaming_manager.emit_round_complete(session_id, 2, "Starting Round 3: Voting Phase")

    debate_summary = "\n".join([
        f"{m['from_agent']} -> {m['to_agent']}: {m['content'][:100]}"
        for m in state.get("cross_examinations", [])
    ])

    full_context = {
        "idea": idea.get("idea_text", idea.get("solution", "")),
        "debate_summary": debate_summary or "Cross-examination completed.",
        "scorecard": {},
    }

    tasks = [
        _run_agent_safely(agent_cls, "vote", full_context)
        for agent_cls in EXECUTIVE_AGENTS.values()
    ]
    results = await asyncio.gather(*tasks)

    votes = {}
    for name, vote_result in results:
        votes[name] = vote_result
        await streaming_manager.emit_vote(
            session_id, name,
            vote_result.get("vote", "CONDITIONAL"),
            vote_result.get("confidence", 50),
            vote_result.get("conditions", ""),
        )

    await streaming_manager.emit_round_complete(session_id, 3, "Round 3 Complete — All votes cast")
    return {"votes": votes, "current_round": 4}


# ── Node 4: Round 4 — Moderator Synthesis ────────────────────────────────────

async def round4_moderator_node(state: BoardroomState) -> dict:
    session_id = state["session_id"]

    await streaming_manager.emit_round_complete(session_id, 3, "Starting Round 4: Moderator Synthesis")
    await streaming_manager.emit_agent_start(session_id, "Moderator", 4)

    moderator = ModeratorAgent()
    try:
        synthesis = await asyncio.wait_for(
            moderator.synthesize(state),
            timeout=120.0,  # moderator has a larger prompt — give it more time
        )
    except asyncio.TimeoutError:
        logger.error("Moderator timed out — using fallback")
        synthesis = {
            "executive_summary": "Boardroom analysis completed. See individual agent reports for details.",
            "scorecard": {}, "vote_tally": {}, "investment_decision": "CONDITIONAL",
            "key_strengths": [], "key_concerns": [], "next_steps": [],
        }

    scorecard   = synthesis.get("scorecard", {})
    vote_tally  = synthesis.get("vote_tally", {"FUND": 0, "REJECT": 0, "CONDITIONAL": 0})
    decision    = synthesis.get("investment_decision", "CONDITIONAL")

    await streaming_manager.emit_agent_complete(session_id, "Moderator", 4, synthesis)
    await streaming_manager.emit_round_complete(session_id, 4, f"Round 4 Complete — Decision: {decision}")

    return {
        "scorecard": {
            **scorecard,
            "investment_decision":  decision,
            "vote_tally":           vote_tally,
            "conditions":           synthesis.get("conditions", ""),
            "executive_summary":    synthesis.get("executive_summary", ""),
            "key_consensus_points": synthesis.get("key_consensus_points", []),
            "key_conflicts":        synthesis.get("key_conflicts", []),
            "key_strengths":        synthesis.get("key_strengths", []),
            "key_concerns":         synthesis.get("key_concerns", []),
            "next_steps":           synthesis.get("next_steps", []),
            "dissenting_views":     synthesis.get("dissenting_views", []),
        },
        "current_round": 5,
    }


# ── Node 5: Output Generation ─────────────────────────────────────────────────

async def generate_outputs_node(state: BoardroomState) -> dict:
    from engines.financial_engine import FinancialEngine
    from engines.market_intelligence import MarketIntelligenceEngine
    from engines.investment_memo_generator import InvestmentMemoGenerator

    session_id = state["session_id"]
    idea       = state["structured_idea"]
    analyses   = state.get("agent_analyses") or {}
    cfo_data   = analyses.get("CFO",  {}).get("round1", {}).get("structured_data", {})
    risk_data  = analyses.get("Risk", {}).get("round1", {}).get("structured_data", {})
    cpo_data   = analyses.get("CPO",  {}).get("round1", {}).get("structured_data", {})

    await streaming_manager.emit(session_id, "status", {"message": "Generating outputs...", "phase": "outputs"})

    financial_model = {}
    try:
        financial_model = await FinancialEngine().generate(idea, cfo_data, state.get("scenario_params") or {})
    except Exception as e:
        logger.error(f"Financial engine: {e}")

    competitor_analysis = {}
    try:
        competitor_analysis = await MarketIntelligenceEngine().analyze(idea)
    except Exception as e:
        logger.error(f"Market intel: {e}")
        competitor_analysis = {
            "competitors": [], "swot": {"strengths": [], "weaknesses": [], "opportunities": [], "threats": []},
            "market_gap": "Analysis unavailable", "positioning_recommendation": "Analysis unavailable",
            "tam_estimate": "Analysis unavailable",
        }

    roadmap = {}
    try:
        roadmap = await _build_roadmap(cpo_data)
    except Exception as e:
        logger.error(f"Roadmap: {e}")

    risk_matrix = {
        "risks": risk_data.get("risk_matrix", []),
        "overall_risk_level": risk_data.get("overall_risk_level", "medium"),
        "top_risk": (risk_data.get("top_three_failure_modes") or ["Unknown"])[0],
    }

    synth = state.get("scorecard") or {}
    final_report = {
        "session_id":        session_id,
        "startup_idea":      idea.get("idea_text", ""),
        "structured_idea":   idea,
        "scorecard":         synth,
        "financial_model":   financial_model,
        "competitor_analysis": competitor_analysis,
        "roadmap":           roadmap,
        "risk_matrix":       risk_matrix,
        "agent_analyses":    analyses,
        "votes":             state.get("votes") or {},
        "vote_tally":        synth.get("vote_tally", {}),
        "executive_summary": synth.get("executive_summary", ""),
        "investment_decision": synth.get("investment_decision", "CONDITIONAL"),
        "key_strengths":     synth.get("key_strengths", []),
        "key_concerns":      synth.get("key_concerns", []),
        "next_steps":        synth.get("next_steps", []),
        "created_at":        datetime.utcnow().isoformat(),
    }

    pitch_path = ""
    try:
        pitch_path = await InvestmentMemoGenerator().generate(final_report)
    except Exception as e:
        logger.error(f"Investment memo: {e}")

    await streaming_manager.emit_final_report(session_id, final_report)
    await streaming_manager.emit_done(session_id)

    return {
        "financial_model": financial_model, "competitor_analysis": competitor_analysis,
        "roadmap": roadmap, "risk_matrix": risk_matrix,
        "final_report": final_report, "pitch_deck_path": pitch_path,
    }


async def _build_roadmap(cpo_data: dict) -> dict:
    return {
        "mvp_features":   cpo_data.get("mvp_features", []),
        "phase2_features": cpo_data.get("phase2_features", []),
        "phase3_features": cpo_data.get("phase3_features", []),
        "phases": [
            {"phase": "Phase 1 — Foundation", "months": "1-3",
             "milestones": ["Team formation", "Architecture design", "MVP scoping"],
             "hiring_needs": ["CTO/Lead Engineer", "Product Manager"]},
            {"phase": "Phase 2 — Build", "months": "4-6",
             "milestones": ["MVP development", "Alpha testing", "First 10 users"],
             "hiring_needs": ["Frontend Engineer", "Backend Engineer"]},
            {"phase": "Phase 3 — Launch", "months": "7-9",
             "milestones": ["Public beta", "100 users", "First revenue"],
             "hiring_needs": ["Growth Lead", "Customer Success"]},
            {"phase": "Phase 4 — Scale", "months": "10-12",
             "milestones": ["1000 users", "Series A prep", "Market expansion"],
             "hiring_needs": ["Sales Lead", "Data Engineer"]},
        ],
        "total_timeline_months": 12,
    }


# ── Graph Assembly ────────────────────────────────────────────────────────────

def build_graph():
    workflow = StateGraph(BoardroomState)

    workflow.add_node("process_idea",     process_idea_node)
    workflow.add_node("round1_analysis",  round1_analysis_node)
    workflow.add_node("round2_cross_exam", round2_cross_exam_node)
    workflow.add_node("round3_voting",    round3_voting_node)
    workflow.add_node("round4_moderator", round4_moderator_node)
    workflow.add_node("generate_outputs", generate_outputs_node)

    workflow.set_entry_point("process_idea")
    workflow.add_edge("process_idea",      "round1_analysis")
    workflow.add_edge("round1_analysis",   "round2_cross_exam")
    workflow.add_edge("round2_cross_exam", "round3_voting")
    workflow.add_edge("round3_voting",     "round4_moderator")
    workflow.add_edge("round4_moderator",  "generate_outputs")
    workflow.add_edge("generate_outputs",  END)

    return workflow.compile()


boardroom_graph = build_graph()


async def run_analysis(session_id: str, startup_input: dict, scenario_params: dict = None) -> dict:
    state = initial_state(session_id, startup_input, scenario_params)
    try:
        return await boardroom_graph.ainvoke(state)
    except Exception as e:
        logger.error(f"Graph failed for {session_id}: {e}")
        await streaming_manager.emit_error(session_id, str(e))
        await streaming_manager.emit_done(session_id)
        raise
