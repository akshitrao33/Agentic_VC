"""Report and investment memo download routes."""

from __future__ import annotations
from pathlib import Path
from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from memory.long_term import get_session
from engines.investment_memo_generator import InvestmentMemoGenerator

router = APIRouter(prefix="/api/reports", tags=["reports"])


@router.get("/{session_id}")
async def get_report(session_id: str):
    session = await get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    report = session.get("final_report", {})
    if not report:
        raise HTTPException(status_code=202, detail="Analysis still running")
    return report


@router.get("/{session_id}/scorecard")
async def get_scorecard(session_id: str):
    session = await get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    report = session.get("final_report", {})
    return {
        "scorecard": report.get("scorecard", {}),
        "investment_decision": report.get("investment_decision", "UNKNOWN"),
        "vote_tally": report.get("vote_tally", {}),
    }


@router.post("/{session_id}/memo")
async def generate_memo(session_id: str):
    """Generate (or re-generate) the VC investment memo PDF."""
    session = await get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    report = session.get("final_report", {})
    if not report:
        raise HTTPException(status_code=400, detail="Analysis not complete")

    path = await InvestmentMemoGenerator().generate(report)
    if not path or not Path(path).exists():
        raise HTTPException(status_code=500, detail="Memo generation failed")

    return {"download_url": f"/api/reports/{session_id}/memo/download", "path": path}


@router.get("/{session_id}/memo/download")
async def download_memo(session_id: str):
    session = await get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    memo_dir = Path("./investment_memos")
    matches = sorted(memo_dir.glob(f"investment_memo_{session_id[:8]}*.pdf"), reverse=True)
    if not matches:
        raise HTTPException(status_code=404, detail="Memo not found — generate it first via POST /memo")

    return FileResponse(
        str(matches[0]),
        media_type="application/pdf",
        filename=f"ASVS_InvestmentMemo_{session_id[:8]}.pdf",
    )
