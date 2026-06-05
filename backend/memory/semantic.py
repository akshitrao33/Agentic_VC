"""
Semantic memory — ChromaDB vector store for cross-session pattern learning.
Stores completed startup analyses as embeddings for future similarity retrieval.
"""

from __future__ import annotations
import os
import json
import logging
from typing import Optional

logger = logging.getLogger(__name__)

CHROMA_PERSIST_DIR = os.getenv("CHROMA_PERSIST_DIR", "./chroma_db")
COLLECTION_NAME = "startup_analyses"


class SemanticMemory:
    def __init__(self):
        self._client = None
        self._collection = None

    def _get_client(self):
        if self._client is None:
            try:
                import chromadb
                self._client = chromadb.PersistentClient(path=CHROMA_PERSIST_DIR)
                self._collection = self._client.get_or_create_collection(
                    name=COLLECTION_NAME,
                    metadata={"hnsw:space": "cosine"},
                )
            except Exception as e:
                logger.warning(f"ChromaDB init failed: {e}")
        return self._client

    async def store_analysis(self, session_id: str, startup_idea: str, report: dict) -> None:
        client = self._get_client()
        if not client:
            return

        try:
            document = (
                f"Startup: {startup_idea}\n"
                f"Decision: {report.get('investment_decision', 'UNKNOWN')}\n"
                f"Score: {report.get('scorecard', {}).get('weighted_score', 0)}\n"
                f"Key Strengths: {', '.join(report.get('key_strengths', []))}\n"
                f"Key Concerns: {', '.join(report.get('key_concerns', []))}"
            )
            self._collection.add(
                documents=[document],
                ids=[session_id],
                metadatas=[{
                    "session_id": session_id,
                    "decision": report.get("investment_decision", "UNKNOWN"),
                    "score": float(report.get("scorecard", {}).get("weighted_score", 0)),
                    "industry": report.get("structured_idea", {}).get("industry", "unknown"),
                }],
            )
        except Exception as e:
            logger.warning(f"ChromaDB store failed: {e}")

    async def find_similar(self, startup_idea: str, n_results: int = 3) -> list[dict]:
        client = self._get_client()
        if not client:
            return []

        try:
            results = self._collection.query(
                query_texts=[startup_idea],
                n_results=min(n_results, 10),
            )
            similar = []
            docs = results.get("documents", [[]])[0]
            metas = results.get("metadatas", [[]])[0]
            distances = results.get("distances", [[]])[0]
            for doc, meta, dist in zip(docs, metas, distances):
                similar.append({
                    "session_id": meta.get("session_id"),
                    "decision": meta.get("decision"),
                    "score": meta.get("score"),
                    "similarity": round(1 - float(dist), 3),
                    "summary": doc[:300],
                })
            return similar
        except Exception as e:
            logger.warning(f"ChromaDB query failed: {e}")
            return []


semantic_memory = SemanticMemory()
