from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from uuid import uuid4
from datetime import datetime, timezone

import chromadb

from app.config import get_settings
from app.services.embeddings import embed_texts


class MeetingMemoryStore:
    def __init__(self) -> None:
        settings = get_settings()
        self._path = Path(settings["chroma_dir"])
        self._path.mkdir(parents=True, exist_ok=True)
        self._client = chromadb.PersistentClient(path=str(self._path))
        self._collection = self._client.get_or_create_collection(
            name="meeting_memory",
            metadata={"hnsw:space": "cosine"},
        )

    def write_meeting(
        self,
        *,
        meeting_id: str | None,
        transcript: str,
        summary: str,
        topics: list[str],
        actions: list[dict],
        title: str | None = None,
        project: str | None = None,
        participants: list[str] | None = None,
        source_type: str = "transcript",
        source_url: str | None = None,
    ) -> tuple[str, list[str]]:
        meeting_id = meeting_id or str(uuid4())
        created_at = datetime.now(timezone.utc).isoformat()
        document = "\n".join(
            [
                f"Meeting ID: {meeting_id}",
                f"Title: {title or 'Untitled'}",
                f"Project: {project or 'Unassigned'}",
                f"Participants: {', '.join(participants or []) if participants else 'None'}",
                f"Source Type: {source_type}",
                f"Source URL: {source_url or 'None'}",
                f"Created At: {created_at}",
                f"Topics: {', '.join(topics) if topics else 'None'}",
                f"Summary: {summary}",
                f"Actions: {actions}",
                f"Transcript: {transcript}",
            ]
        )
        memory_id = str(uuid4())
        embedding = embed_texts([document])[0]

        self._collection.add(
            ids=[memory_id],
            documents=[document],
            embeddings=[embedding],
            metadatas=[
                {
                    "meeting_id": meeting_id,
                    "title": title or "",
                    "project": project or "",
                    "participants": ", ".join(participants or []),
                    "topics": ", ".join(topics),
                    "has_actions": bool(actions),
                    "source_type": source_type,
                    "source_url": source_url or "",
                    "created_at": created_at,
                }
            ],
        )
        return meeting_id, [memory_id]

    def search(self, query: str, limit: int = 5) -> list[dict]:
        results = self._collection.query(
            query_embeddings=embed_texts([query]),
            n_results=limit,
        )
        documents = results.get("documents", [[]])[0]
        metadatas = results.get("metadatas", [[]])[0]
        ids = results.get("ids", [[]])[0]

        matches: list[dict] = []
        for idx, document in enumerate(documents):
            matches.append(
                {
                    "id": ids[idx] if idx < len(ids) else None,
                    "document": document,
                    "metadata": metadatas[idx] if idx < len(metadatas) else {},
                }
            )
        return matches

    def get_meeting(self, meeting_id: str) -> dict | None:
        results = self._collection.get(
            where={"meeting_id": meeting_id},
            include=["documents", "metadatas"],
        )

        ids = results.get("ids", [])
        documents = results.get("documents", [])
        metadatas = results.get("metadatas", [])

        if not ids:
            return None

        return {
            "memory_id": ids[0],
            "meeting_id": meeting_id,
            "document": documents[0] if documents else "",
            "metadata": metadatas[0] if metadatas else {},
        }

    def list_meetings(self, limit: int = 20) -> list[dict]:
        results = self._collection.get(
            limit=limit,
            include=["documents", "metadatas"],
        )

        ids = results.get("ids", [])
        documents = results.get("documents", [])
        metadatas = results.get("metadatas", [])

        meetings: list[dict] = []
        for idx, memory_id in enumerate(ids):
            meetings.append(
                {
                    "memory_id": memory_id,
                    "document": documents[idx] if idx < len(documents) else "",
                    "metadata": metadatas[idx] if idx < len(metadatas) else {},
                }
            )
        return meetings


@lru_cache(maxsize=1)
def get_memory_store() -> MeetingMemoryStore:
    return MeetingMemoryStore()
