from __future__ import annotations

from app.memory.chroma_store import get_memory_store
from app.models import ActionItem, MeetingSummary
from app.prompts.action_prompt import ACTION_PROMPT_TEMPLATE
from app.prompts.summary_prompt import SUMMARY_PROMPT_TEMPLATE
from app.prompts.topic_prompt import TOPIC_PROMPT_TEMPLATE
from app.services.llm import llm
from app.services.whisper_service import transcribe_audio
from app.utils.parsing import safe_json_loads


def extract_topics(transcript: str) -> list[str]:
    response = llm.invoke(TOPIC_PROMPT_TEMPLATE.format(transcript=transcript))
    payload = safe_json_loads(response.content, {"topics": []})
    return list(payload.get("topics", []))


def generate_summary(transcript: str) -> MeetingSummary:
    response = llm.invoke(SUMMARY_PROMPT_TEMPLATE.format(transcript=transcript))
    payload = safe_json_loads(
        response.content,
        {
            "summary": response.content.strip(),
            "decisions": [],
            "blockers": [],
            "next_steps": [],
        },
    )
    return MeetingSummary.model_validate(payload)


def extract_actions(transcript: str) -> list[ActionItem]:
    response = llm.invoke(ACTION_PROMPT_TEMPLATE.format(transcript=transcript))
    payload = safe_json_loads(response.content, {"actions": []})
    action_payload = payload.get("actions", [])
    return [ActionItem.model_validate(item) for item in action_payload]


def analyze_transcript(
    transcript: str,
    *,
    meeting_id: str | None = None,
    title: str | None = None,
    project: str | None = None,
    participants: list[str] | None = None,
    source_type: str = "transcript",
    source_url: str | None = None,
) -> dict:
    topics = extract_topics(transcript)
    summary = generate_summary(transcript)
    actions = extract_actions(transcript)

    memory_store = get_memory_store()
    persisted_meeting_id, memory_ids = memory_store.write_meeting(
        meeting_id=meeting_id,
        transcript=transcript,
        summary=summary.summary,
        topics=topics,
        actions=[action.model_dump() for action in actions],
        title=title,
        project=project,
        participants=participants or [],
        source_type=source_type,
        source_url=source_url,
    )

    return {
        "meeting_id": persisted_meeting_id,
        "transcript": transcript,
        "topics": topics,
        "summary": summary.model_dump(),
        "actions": [action.model_dump() for action in actions],
        "memory_ids": memory_ids,
        "source_type": source_type,
        "title": title,
        "project": project,
        "participants": participants or [],
        "source_url": source_url,
    }


def analyze_audio(
    audio_path: str,
    *,
    meeting_id: str | None = None,
    title: str | None = None,
    project: str | None = None,
    participants: list[str] | None = None,
    source_url: str | None = None,
) -> dict:
    transcript = transcribe_audio(audio_path)
    result = analyze_transcript(
        transcript,
        meeting_id=meeting_id,
        title=title,
        project=project,
        participants=participants,
        source_type="audio",
        source_url=source_url,
    )
    result["audio_path"] = audio_path
    return result
