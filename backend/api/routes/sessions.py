"""Session management routes."""

from fastapi import APIRouter, HTTPException
from memory.long_term import list_sessions, get_session, delete_session
from memory.semantic import semantic_memory

router = APIRouter(prefix="/api/sessions", tags=["sessions"])


@router.get("")
async def get_sessions(limit: int = 20):
    sessions = await list_sessions(limit=limit)
    return {"sessions": sessions, "count": len(sessions)}


@router.get("/{session_id}")
async def get_session_detail(session_id: str):
    session = await get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return session


@router.delete("/{session_id}")
async def delete_session_route(session_id: str):
    deleted = await delete_session(session_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Session not found")
    return {"deleted": True, "session_id": session_id}


@router.get("/{session_id}/similar")
async def find_similar_sessions(session_id: str):
    session = await get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    similar = await semantic_memory.find_similar(session.get("startup_idea", ""), n_results=3)
    return {"similar_sessions": similar}
