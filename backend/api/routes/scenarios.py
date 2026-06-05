"""Scenario simulation routes — what-if analysis."""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional

from memory.long_term import get_session
from engines.scenario_simulator import ScenarioSimulator

router = APIRouter(prefix="/api/scenarios", tags=["scenarios"])


class ScenarioRequest(BaseModel):
    session_id: str
    marketing_budget_multiplier: float = 1.0
    pricing_multiplier: float = 1.0
    market_growth_rate: float = 0.15
    competitor_entered: bool = False
    team_size_change: int = 0
    custom_assumption: Optional[str] = None


@router.post("/simulate")
async def simulate_scenario(request: ScenarioRequest):
    session = await get_session(request.session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    report = session.get("final_report", {})
    if not report:
        raise HTTPException(status_code=400, detail="Session analysis not complete yet")

    params = request.model_dump(exclude={"session_id"})
    simulator = ScenarioSimulator()
    result = await simulator.simulate(report, params)
    return result
