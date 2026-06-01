from pydantic import BaseModel, Field


class TopicExtraction(BaseModel):
    topics: list[str] = Field(default_factory=list)


class ActionItem(BaseModel):
    task: str
    owner: str | None = None
    deadline: str | None = None
    status: str = "open"


class ActionExtraction(BaseModel):
    actions: list[ActionItem] = Field(default_factory=list)


class MeetingSummary(BaseModel):
    summary: str
    decisions: list[str] = Field(default_factory=list)
    blockers: list[str] = Field(default_factory=list)
    next_steps: list[str] = Field(default_factory=list)


class MeetingAnalysisResponse(BaseModel):
    audio_path: str | None = None
    transcript: str
    topics: list[str] = Field(default_factory=list)
    summary: MeetingSummary
    actions: list[ActionItem] = Field(default_factory=list)
    meeting_id: str | None = None
    memory_ids: list[str] = Field(default_factory=list)
    source_type: str = "audio"
    title: str | None = None
    project: str | None = None
    participants: list[str] = Field(default_factory=list)
    source_url: str | None = None


class AnalyzeMeetingRequest(BaseModel):
    audio_path: str | None = None
    meeting_id: str | None = None
    title: str | None = None
    project: str | None = None
    participants: list[str] = Field(default_factory=list)
    source_url: str | None = None


class AnalyzeTranscriptRequest(BaseModel):
    transcript: str
    meeting_id: str | None = None
    title: str | None = None
    project: str | None = None
    participants: list[str] = Field(default_factory=list)
    source_url: str | None = None


class TeamsTranscriptRequest(BaseModel):
    transcript: str
    meeting_id: str | None = None
    title: str | None = None
    project: str | None = None
    participants: list[str] = Field(default_factory=list)
    source_url: str | None = None


class TeamsMeetingCreateRequest(BaseModel):
    subject: str
    start_datetime: str | None = None
    end_datetime: str | None = None


class TeamsMeetingCreateResponse(BaseModel):
    configured: bool = False
    online_meeting: dict = Field(default_factory=dict)
    graph_scope: str | None = None


class TeamsLiveStatusResponse(BaseModel):
    configured: bool = False
    tenant_id: str | None = None
    bot_app_id: str | None = None
    webhook_url: str | None = None
    online_meeting_user_id: str | None = None
    graph_scope: str | None = None


class TeamsIncomingCallWebhookResponse(BaseModel):
    mode: str
    action: str


class TeamsAudioStreamChunkRequest(BaseModel):
    session_id: str
    chunk_base64: str
    is_final: bool = False


class TeamsAudioStreamChunkResponse(BaseModel):
    session_id: str
    chunk_count: int = 0
    transcript: str | None = None
    finalized: bool = False


class TeamsAudioStreamStatusResponse(BaseModel):
    found: bool = False
    session_id: str
    chunk_count: int | None = None
    sample_rate: int | None = None
    channels: int | None = None
    sample_width: int | None = None


class MeetingSearchRequest(BaseModel):
    query: str
    limit: int = 5


class MeetingMemoryEntry(BaseModel):
    id: str
    meeting_id: str | None = None
    document: str
    metadata: dict = Field(default_factory=dict)


class MeetingMemorySearchResponse(BaseModel):
    query: str
    results: list[MeetingMemoryEntry] = Field(default_factory=list)


class MeetingDetailsResponse(BaseModel):
    meeting_id: str
    memory_id: str | None = None
    document: str
    metadata: dict = Field(default_factory=dict)
