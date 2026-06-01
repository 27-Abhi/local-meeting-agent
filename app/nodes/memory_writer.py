from uuid import uuid4

from app.memory.chroma_store import get_memory_store


def memory_writer_node(state):
    summary = state.get("summary", {})
    topics = state.get("topics", [])
    actions = state.get("actions", [])
    transcript = state.get("transcript", "")
    meeting_id = state.get("meeting_id") or str(uuid4())

    memory_store = get_memory_store()
    persisted_meeting_id, memory_ids = memory_store.write_meeting(
        meeting_id=meeting_id,
        transcript=transcript,
        summary=summary.get("summary", ""),
        topics=topics,
        actions=actions,
    )

    return {
        "meeting_id": persisted_meeting_id,
        "memory_ids": memory_ids,
    }
