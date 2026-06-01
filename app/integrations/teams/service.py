from app.models import MeetingAnalysisResponse
from app.services.meeting_analysis import analyze_transcript


def analyze_teams_transcript(
    *,
    transcript: str,
    meeting_id: str | None = None,
    title: str | None = None,
    project: str | None = None,
    participants: list[str] | None = None,
    source_url: str | None = None,
) -> MeetingAnalysisResponse:
    result = analyze_transcript(
        transcript,
        meeting_id=meeting_id,
        title=title,
        project=project,
        participants=participants,
        source_type="teams_transcript",
        source_url=source_url,
    )
    return MeetingAnalysisResponse(
        audio_path=None,
        transcript=result["transcript"],
        topics=result["topics"],
        summary=result["summary"],
        actions=result["actions"],
        meeting_id=result["meeting_id"],
        memory_ids=result["memory_ids"],
        source_type=result["source_type"],
        title=result["title"],
        project=result["project"],
        participants=result["participants"],
        source_url=result.get("source_url"),
    )
