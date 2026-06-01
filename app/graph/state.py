from typing import TypedDict

class MeetingState(TypedDict, total=False):
    audio_path: str
    transcript: str
    summary: dict
    topics: list[str]
    actions: list[dict]
    meeting_id: str
    memory_ids: list[str]
