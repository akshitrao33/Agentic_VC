"""
Long-term memory — SQLite-backed session store.
Persists completed boardroom sessions for history view and cross-session learning.
"""

from __future__ import annotations
import json
import logging
from datetime import datetime
from sqlalchemy import Column, String, Text, DateTime, Float
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy import select
import os

logger = logging.getLogger(__name__)

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///./asvs.db")

engine = create_async_engine(DATABASE_URL, echo=False)
AsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


class SessionRecord(Base):
    __tablename__ = "sessions"

    id = Column(String, primary_key=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    startup_idea = Column(Text)
    investment_decision = Column(String)
    weighted_score = Column(Float, nullable=True)
    final_report = Column(Text)  # JSON
    status = Column(String, default="running")  # running | complete | error


async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def save_session(session_id: str, startup_idea: str, final_report: dict) -> None:
    async with AsyncSessionLocal() as db:
        scorecard = final_report.get("scorecard", {})

        result = await db.execute(select(SessionRecord).where(SessionRecord.id == session_id))
        record = result.scalar_one_or_none()

        if record:
            # UPDATE existing row (created by create_session_record at analysis start)
            record.investment_decision = final_report.get("investment_decision", "UNKNOWN")
            record.weighted_score = scorecard.get("weighted_score")
            record.final_report = json.dumps(final_report)
            record.status = "complete"
        else:
            # INSERT — shouldn't normally happen, but handle gracefully
            record = SessionRecord(
                id=session_id,
                startup_idea=startup_idea,
                investment_decision=final_report.get("investment_decision", "UNKNOWN"),
                weighted_score=scorecard.get("weighted_score"),
                final_report=json.dumps(final_report),
                status="complete",
            )
            db.add(record)

        await db.commit()


async def create_session_record(session_id: str, startup_idea: str) -> None:
    async with AsyncSessionLocal() as db:
        record = SessionRecord(id=session_id, startup_idea=startup_idea, final_report="{}")
        db.add(record)
        await db.commit()


async def update_session_status(session_id: str, status: str) -> None:
    async with AsyncSessionLocal() as db:
        result = await db.execute(select(SessionRecord).where(SessionRecord.id == session_id))
        record = result.scalar_one_or_none()
        if record:
            record.status = status
            await db.commit()


async def get_session(session_id: str) -> dict | None:
    async with AsyncSessionLocal() as db:
        result = await db.execute(select(SessionRecord).where(SessionRecord.id == session_id))
        record = result.scalar_one_or_none()
        if not record:
            return None
        report = {}
        try:
            report = json.loads(record.final_report or "{}")
        except Exception:
            pass
        return {
            "id": record.id,
            "startup_idea": record.startup_idea,
            "investment_decision": record.investment_decision,
            "weighted_score": record.weighted_score,
            "status": record.status,
            "created_at": record.created_at.isoformat() if record.created_at else None,
            "final_report": report,
        }


async def delete_session(session_id: str) -> bool:
    async with AsyncSessionLocal() as db:
        result = await db.execute(select(SessionRecord).where(SessionRecord.id == session_id))
        record = result.scalar_one_or_none()
        if not record:
            return False
        await db.delete(record)
        await db.commit()
        return True


async def list_sessions(limit: int = 20) -> list[dict]:
    async with AsyncSessionLocal() as db:
        result = await db.execute(
            select(SessionRecord)
            .order_by(SessionRecord.created_at.desc())
            .limit(limit)
        )
        records = result.scalars().all()
        return [
            {
                "id": r.id,
                "startup_idea": r.startup_idea,
                "investment_decision": r.investment_decision,
                "weighted_score": r.weighted_score,
                "status": r.status,
                "created_at": r.created_at.isoformat() if r.created_at else None,
            }
            for r in records
        ]
