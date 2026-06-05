"""
In-memory SSE event bus. Each analysis session gets its own asyncio.Queue.
Agents push events → FastAPI SSE endpoint pulls and streams to browser.
"""

import asyncio
import json
from datetime import datetime
from typing import AsyncGenerator


class StreamingManager:
    def __init__(self):
        self._queues: dict[str, asyncio.Queue] = {}

    def create_session(self, session_id: str) -> None:
        self._queues[session_id] = asyncio.Queue()

    def get_queue(self, session_id: str) -> asyncio.Queue | None:
        return self._queues.get(session_id)

    async def emit(self, session_id: str, event_type: str, data: dict) -> None:
        queue = self._queues.get(session_id)
        if queue is None:
            return
        event = {
            "type": event_type,
            "timestamp": datetime.utcnow().isoformat(),
            **data,
        }
        await queue.put(event)

    async def emit_agent_start(self, session_id: str, agent: str, round_num: int) -> None:
        await self.emit(session_id, "agent_start", {"agent": agent, "round": round_num})

    async def emit_agent_thinking(self, session_id: str, agent: str, content: str) -> None:
        await self.emit(session_id, "agent_thinking", {"agent": agent, "content": content})

    async def emit_agent_complete(self, session_id: str, agent: str, round_num: int, analysis: dict) -> None:
        await self.emit(session_id, "agent_complete", {
            "agent": agent,
            "round": round_num,
            "analysis": analysis,
        })

    async def emit_round_complete(self, session_id: str, round_num: int, label: str) -> None:
        await self.emit(session_id, "round_complete", {"round": round_num, "label": label})

    async def emit_cross_exam(self, session_id: str, from_agent: str, to_agent: str, content: str, msg_type: str) -> None:
        await self.emit(session_id, "cross_exam_message", {
            "from_agent": from_agent,
            "to_agent": to_agent,
            "content": content,
            "message_type": msg_type,
        })

    async def emit_vote(self, session_id: str, agent: str, vote: str, confidence: int, conditions: str = "") -> None:
        await self.emit(session_id, "vote_cast", {
            "agent": agent,
            "vote": vote,
            "confidence": confidence,
            "conditions": conditions,
        })

    async def emit_final_report(self, session_id: str, report: dict) -> None:
        await self.emit(session_id, "final_report", {"report": report})

    async def emit_done(self, session_id: str) -> None:
        await self.emit(session_id, "done", {})

    async def emit_error(self, session_id: str, error: str) -> None:
        await self.emit(session_id, "error", {"message": error})

    async def event_generator(self, session_id: str) -> AsyncGenerator[str, None]:
        """Yields SSE-formatted strings for FastAPI EventSourceResponse."""
        queue = self._queues.get(session_id)
        if queue is None:
            yield f"data: {json.dumps({'type': 'error', 'message': 'Session not found'})}\n\n"
            return

        heartbeat_interval = 25  # seconds

        while True:
            try:
                event = await asyncio.wait_for(queue.get(), timeout=heartbeat_interval)
                yield f"data: {json.dumps(event)}\n\n"
                if event.get("type") == "done":
                    break
            except asyncio.TimeoutError:
                yield f"data: {json.dumps({'type': 'heartbeat'})}\n\n"

    def cleanup_session(self, session_id: str) -> None:
        self._queues.pop(session_id, None)


streaming_manager = StreamingManager()
