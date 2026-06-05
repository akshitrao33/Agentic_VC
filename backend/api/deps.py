"""FastAPI shared dependencies."""

from memory.long_term import get_session as _get_session
from fastapi import HTTPException


async def get_session_or_404(session_id: str) -> dict:
    session = await _get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail=f"Session '{session_id}' not found")
    return session
