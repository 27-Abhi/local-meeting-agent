from fastapi import APIRouter, HTTPException
from fastapi.responses import Response

from app.integrations.teams.bot_webhook import inspect_incoming_call_notification
from app.integrations.teams.graph_client import build_bot_manifest_hints, create_online_meeting, get_teams_graph_config
from app.integrations.teams.realtime_audio import get_audio_stream_store
from app.memory.chroma_store import get_memory_store
from app.models import (
    AnalyzeMeetingRequest,
    AnalyzeTranscriptRequest,
    MeetingAnalysisResponse,
    MeetingDetailsResponse,
    MeetingMemoryEntry,
    MeetingMemorySearchResponse,
    MeetingSearchRequest,
    TeamsAudioStreamChunkRequest,
    TeamsAudioStreamChunkResponse,
    TeamsAudioStreamStatusResponse,
    TeamsIncomingCallWebhookResponse,
    TeamsLiveStatusResponse,
    TeamsMeetingCreateRequest,
    TeamsMeetingCreateResponse,
    TeamsTranscriptRequest,
)
from app.integrations.teams.service import analyze_teams_transcript
from app.services.meeting_analysis import analyze_audio, analyze_transcript

router = APIRouter()


@router.get("/health")
def health_check():
    return {"status": "ok"}


@router.post("/analyze-meeting", response_model=MeetingAnalysisResponse)
def analyze_meeting(request: AnalyzeMeetingRequest):
    audio_path = request.audio_path
    if not audio_path:
        raise HTTPException(status_code=400, detail="audio_path is required")

    result = analyze_audio(
        audio_path,
        meeting_id=request.meeting_id,
        title=request.title,
        project=request.project,
        participants=request.participants,
        source_url=request.source_url,
    )


@router.post("/analyze-transcript", response_model=MeetingAnalysisResponse)
def analyze_transcript_endpoint(request: AnalyzeTranscriptRequest):
    result = analyze_transcript(
        request.transcript,
        meeting_id=request.meeting_id,
        title=request.title,
        project=request.project,
        participants=request.participants,
        source_type="transcript",
        source_url=request.source_url,
    )
    return MeetingAnalysisResponse(
        audio_path=None,
        transcript=result.get("transcript", ""),
        topics=result.get("topics", []),
        summary=result.get("summary", {"summary": "", "decisions": [], "blockers": [], "next_steps": []}),
        actions=result.get("actions", []),
        meeting_id=result.get("meeting_id"),
        memory_ids=result.get("memory_ids", []),
        source_type=result.get("source_type", "transcript"),
        title=result.get("title"),
        project=result.get("project"),
        participants=result.get("participants", []),
        source_url=result.get("source_url"),
    )
    return MeetingAnalysisResponse(
        audio_path=audio_path,
        transcript=result.get("transcript", ""),
        topics=result.get("topics", []),
        summary=result.get("summary", {"summary": "", "decisions": [], "blockers": [], "next_steps": []}),
        actions=result.get("actions", []),
        meeting_id=result.get("meeting_id"),
        memory_ids=result.get("memory_ids", []),
        source_type=result.get("source_type", "audio"),
        title=result.get("title"),
        project=result.get("project"),
        participants=result.get("participants", []),
        source_url=result.get("source_url"),
    )


@router.post("/integrations/teams/transcripts", response_model=MeetingAnalysisResponse)
def analyze_teams_transcript_endpoint(request: TeamsTranscriptRequest):
    result = analyze_teams_transcript(
        transcript=request.transcript,
        meeting_id=request.meeting_id,
        title=request.title,
        project=request.project,
        participants=request.participants,
        source_url=request.source_url,
    )
    return result


@router.get("/integrations/teams/live/status", response_model=TeamsLiveStatusResponse)
def teams_live_status():
    config = get_teams_graph_config()
    hints = build_bot_manifest_hints()
    return TeamsLiveStatusResponse(
        configured=config.is_configured,
        tenant_id=hints.get("tenant_id") or None,
        bot_app_id=hints.get("bot_app_id") or None,
        webhook_url=hints.get("webhook_url") or None,
        online_meeting_user_id=config.online_meeting_user_id or None,
        graph_scope=config.scope,
    )


@router.post("/integrations/teams/live/meetings", response_model=TeamsMeetingCreateResponse)
def teams_create_online_meeting(request: TeamsMeetingCreateRequest):
    config = get_teams_graph_config()
    if not config.is_configured:
        raise HTTPException(
            status_code=503,
            detail="Teams Graph config is incomplete. Set TEAMS_TENANT_ID, TEAMS_CLIENT_ID, TEAMS_CLIENT_SECRET, and TEAMS_ONLINE_MEETING_USER_ID.",
        )

    meeting = create_online_meeting(
        request.subject,
        start=request.start_datetime,
        end=request.end_datetime,
    )
    return TeamsMeetingCreateResponse(
        configured=True,
        online_meeting=meeting,
        graph_scope=config.scope,
    )


@router.post("/integrations/teams/calls/webhook")
def teams_call_webhook(payload: dict):
    result = inspect_incoming_call_notification(payload)
    if result["action"] == "return_204_and_wait_for_graph_callback":
        return Response(status_code=204)
    return TeamsIncomingCallWebhookResponse(**result)


@router.post("/integrations/teams/media/audio", response_model=TeamsAudioStreamChunkResponse)
def teams_media_audio_chunk(request: TeamsAudioStreamChunkRequest):
    store = get_audio_stream_store()
    session = store.append_base64_chunk(request.session_id, request.chunk_base64)
    if not request.is_final:
        return TeamsAudioStreamChunkResponse(
            session_id=session.session_id,
            chunk_count=len(session.chunks),
            finalized=False,
        )

    _, transcript = store.finalize(request.session_id)
    analysis = analyze_teams_transcript(
        transcript=transcript,
        title=f"Teams stream {request.session_id}",
        source_url="teams://live-stream",
    )
    return TeamsAudioStreamChunkResponse(
        session_id=request.session_id,
        chunk_count=len(session.chunks),
        transcript=analysis.transcript,
        finalized=True,
    )


@router.get("/integrations/teams/media/audio/{session_id}", response_model=TeamsAudioStreamStatusResponse)
def teams_media_audio_status(session_id: str):
    store = get_audio_stream_store()
    return TeamsAudioStreamStatusResponse(**store.snapshot(session_id))


@router.get("/search-memory", response_model=MeetingMemorySearchResponse)
def search_memory(q: str, limit: int = 5):
    memory_store = get_memory_store()
    results = memory_store.search(q, limit=limit)
    return MeetingMemorySearchResponse(
        query=q,
        results=[
            MeetingMemoryEntry(
                id=item.get("id") or "",
                meeting_id=item.get("metadata", {}).get("meeting_id"),
                document=item.get("document", ""),
                metadata=item.get("metadata", {}),
            )
            for item in results
        ],
    )


@router.post("/search-memory", response_model=MeetingMemorySearchResponse)
def search_memory_body(request: MeetingSearchRequest):
    memory_store = get_memory_store()
    results = memory_store.search(request.query, limit=request.limit)
    return MeetingMemorySearchResponse(
        query=request.query,
        results=[
            MeetingMemoryEntry(
                id=item.get("id") or "",
                meeting_id=item.get("metadata", {}).get("meeting_id"),
                document=item.get("document", ""),
                metadata=item.get("metadata", {}),
            )
            for item in results
        ],
    )


@router.get("/meetings/{meeting_id}", response_model=MeetingDetailsResponse)
def get_meeting(meeting_id: str):
    memory_store = get_memory_store()
    result = memory_store.get_meeting(meeting_id)
    if not result:
        raise HTTPException(status_code=404, detail="meeting not found")

    return MeetingDetailsResponse(
        meeting_id=meeting_id,
        memory_id=result.get("memory_id"),
        document=result.get("document", ""),
        metadata=result.get("metadata", {}),
    )
