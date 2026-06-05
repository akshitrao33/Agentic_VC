"""Analysis routes — start boardroom analysis + SSE streaming."""

from __future__ import annotations
import uuid
import asyncio
import logging
from fastapi import APIRouter, BackgroundTasks, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import Optional

from core.streaming import streaming_manager
from core.graph import run_analysis
from core.llm_config import get_active_provider_info
from memory.long_term import create_session_record, save_session, update_session_status
from memory.semantic import semantic_memory

router = APIRouter(prefix="/api", tags=["analysis"])
logger = logging.getLogger(__name__)


class AnalyzeRequest(BaseModel):
    idea_text: str
    industry: Optional[str] = None
    target_market: Optional[str] = None
    budget_usd: Optional[float] = None
    timeline_months: Optional[int] = None
    team_size: Optional[int] = None
    business_model: Optional[str] = None
    stage: Optional[str] = "idea"


@router.post("/analyze")
async def start_analysis(request: AnalyzeRequest, background_tasks: BackgroundTasks):
    session_id = str(uuid.uuid4())
    streaming_manager.create_session(session_id)
    await create_session_record(session_id, request.idea_text)
    background_tasks.add_task(_run_graph_background, session_id, request.model_dump())
    return {
        "session_id": session_id,
        "stream_url": f"/api/stream/{session_id}",
        "provider": get_active_provider_info(),
    }


async def _run_graph_background(session_id: str, startup_input: dict) -> None:
    final_state = {}
    try:
        final_state = await run_analysis(session_id, startup_input)
        report = final_state.get("final_report") or {}
        if report:
            await save_session(session_id, startup_input.get("idea_text", ""), report)
            await semantic_memory.store_analysis(session_id, startup_input.get("idea_text", ""), report)
            logger.info(f"Session {session_id[:8]} saved — decision: {report.get('investment_decision')}")
        else:
            # generate_outputs_node returned empty — save whatever partial state we have
            logger.warning(f"Session {session_id[:8]} has empty final_report, saving partial state")
            partial = _build_partial_report(session_id, startup_input, final_state)
            await save_session(session_id, startup_input.get("idea_text", ""), partial)
    except Exception as e:
        logger.error(f"Background analysis failed for {session_id}: {e}", exc_info=True)
        # Still try to save partial data from whatever ran before the crash
        partial = _build_partial_report(session_id, startup_input, final_state)
        if partial.get("investment_decision"):
            await save_session(session_id, startup_input.get("idea_text", ""), partial)
        else:
            await update_session_status(session_id, "error")
        await streaming_manager.emit_error(session_id, str(e))
        await streaming_manager.emit_done(session_id)
    finally:
        await asyncio.sleep(60)
        streaming_manager.cleanup_session(session_id)


def _build_partial_report(session_id: str, startup_input: dict, state: dict) -> dict:
    """Build the best possible report from whatever state was collected before failure."""
    from datetime import datetime
    synth = state.get("scorecard") or {}
    return {
        "session_id": session_id,
        "startup_idea": startup_input.get("idea_text", ""),
        "structured_idea": state.get("structured_idea") or {},
        "scorecard": synth,
        "financial_model": state.get("financial_model") or {},
        "competitor_analysis": state.get("competitor_analysis") or {},
        "roadmap": state.get("roadmap") or {},
        "risk_matrix": state.get("risk_matrix") or {},
        "agent_analyses": state.get("agent_analyses") or {},
        "votes": state.get("votes") or {},
        "vote_tally": synth.get("vote_tally") or {},
        "executive_summary": synth.get("executive_summary", ""),
        "investment_decision": synth.get("investment_decision", "CONDITIONAL"),
        "key_strengths": synth.get("key_strengths") or [],
        "key_concerns": synth.get("key_concerns") or [],
        "next_steps": synth.get("next_steps") or [],
        "created_at": datetime.utcnow().isoformat(),
        "_partial": True,
    }


@router.get("/stream/{session_id}")
async def stream_analysis(session_id: str):
    """SSE endpoint — streams live boardroom debate events."""
    queue = streaming_manager.get_queue(session_id)
    if queue is None:
        raise HTTPException(status_code=404, detail="Session stream not found or already closed")

    return StreamingResponse(
        streaming_manager.event_generator(session_id),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@router.get("/provider")
async def get_provider():
    return get_active_provider_info()
