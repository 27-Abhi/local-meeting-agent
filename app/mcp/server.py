from __future__ import annotations

import json

from mcp.server import FastMCP

from app.memory.chroma_store import get_memory_store
from app.services.meeting_analysis import analyze_audio, analyze_transcript
from app.prompts.summary_prompt import SUMMARY_PROMPT_TEMPLATE
from app.prompts.action_prompt import ACTION_PROMPT_TEMPLATE
from app.prompts.topic_prompt import TOPIC_PROMPT_TEMPLATE

mcp = FastMCP(
    name="local-meeting-agent",
    instructions=(
        "Analyze meetings, retrieve prior meeting memory, and expose reusable prompts "
        "for meeting summaries, topic extraction, and action-item extraction."
    ),
    stateless_http=True,
)


@mcp.tool(description="Analyze a meeting audio file and persist the result as meeting memory.")
def analyze_meeting_audio(
    audio_path: str,
    meeting_id: str | None = None,
    title: str | None = None,
    project: str | None = None,
    participants: list[str] | None = None,
    source_url: str | None = None,
) -> dict:
    return analyze_audio(
        audio_path,
        meeting_id=meeting_id,
        title=title,
        project=project,
        participants=participants,
        source_url=source_url,
    )


@mcp.tool(description="Analyze a meeting transcript directly and persist the result as meeting memory.")
def analyze_meeting_transcript(
    transcript: str,
    meeting_id: str | None = None,
    title: str | None = None,
    project: str | None = None,
    participants: list[str] | None = None,
    source_url: str | None = None,
) -> dict:
    return analyze_transcript(
        transcript,
        meeting_id=meeting_id,
        title=title,
        project=project,
        participants=participants,
        source_type="transcript",
        source_url=source_url,
    )


@mcp.tool(description="Search meeting memory with semantic retrieval.")
def search_meetings(query: str, limit: int = 5) -> list[dict]:
    return get_memory_store().search(query, limit=limit)


@mcp.tool(description="Fetch a meeting by meeting_id from persistent memory.")
def get_meeting(meeting_id: str) -> dict:
    result = get_memory_store().get_meeting(meeting_id)
    if result is None:
        return {"found": False, "meeting_id": meeting_id}
    return {"found": True, **result}


@mcp.resource("meeting://{meeting_id}", title="Meeting Record", description="Stored meeting analysis and metadata.")
def meeting_resource(meeting_id: str) -> str:
    result = get_memory_store().get_meeting(meeting_id)
    if result is None:
        return json.dumps({"found": False, "meeting_id": meeting_id}, indent=2)
    return json.dumps(result, indent=2)


@mcp.resource("meetings://latest", title="Latest Meetings", description="Recent stored meeting records.")
def latest_meetings() -> str:
    return json.dumps(get_memory_store().list_meetings(limit=10), indent=2)


@mcp.prompt(
    name="meeting_summary",
    title="Meeting Summary Prompt",
    description="Prompt template for generating a meeting summary with decisions, blockers, and next steps.",
)
def meeting_summary_prompt(transcript: str) -> list[dict]:
    return [
        {
            "role": "user",
            "content": SUMMARY_PROMPT_TEMPLATE.format(transcript=transcript),
        }
    ]


@mcp.prompt(
    name="topic_extraction",
    title="Topic Extraction Prompt",
    description="Prompt template for extracting the main topics from a meeting transcript.",
)
def topic_extraction_prompt(transcript: str) -> list[dict]:
    return [
        {
            "role": "user",
            "content": TOPIC_PROMPT_TEMPLATE.format(transcript=transcript),
        }
    ]


@mcp.prompt(
    name="action_extraction",
    title="Action Extraction Prompt",
    description="Prompt template for extracting meeting action items.",
)
def action_extraction_prompt(transcript: str) -> list[dict]:
    return [
        {
            "role": "user",
            "content": ACTION_PROMPT_TEMPLATE.format(transcript=transcript),
        }
    ]

