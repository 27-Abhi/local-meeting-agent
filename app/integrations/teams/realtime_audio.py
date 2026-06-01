from __future__ import annotations

import base64
import tempfile
import wave
from dataclasses import dataclass, field
from functools import lru_cache

from app.services.whisper_service import transcribe_audio


@dataclass
class AudioStreamSession:
    session_id: str
    sample_rate: int = 16000
    channels: int = 1
    sample_width: int = 2
    chunks: list[bytes] = field(default_factory=list)

    def append_chunk(self, chunk: bytes) -> None:
        self.chunks.append(chunk)

    def to_pcm_bytes(self) -> bytes:
        return b"".join(self.chunks)

    def to_wav_file(self) -> str:
        pcm = self.to_pcm_bytes()
        temp = tempfile.NamedTemporaryFile(delete=False, suffix=".wav")
        with wave.open(temp, "wb") as wav_file:
            wav_file.setnchannels(self.channels)
            wav_file.setsampwidth(self.sample_width)
            wav_file.setframerate(self.sample_rate)
            wav_file.writeframes(pcm)
        temp.close()
        return temp.name


class AudioStreamStore:
    def __init__(self) -> None:
        self._sessions: dict[str, AudioStreamSession] = {}

    def get_or_create(self, session_id: str) -> AudioStreamSession:
        if session_id not in self._sessions:
            self._sessions[session_id] = AudioStreamSession(session_id=session_id)
        return self._sessions[session_id]

    def append_base64_chunk(self, session_id: str, chunk_base64: str) -> AudioStreamSession:
        session = self.get_or_create(session_id)
        session.append_chunk(base64.b64decode(chunk_base64))
        return session

    def finalize(self, session_id: str) -> tuple[AudioStreamSession, str]:
        session = self.get_or_create(session_id)
        wav_path = session.to_wav_file()
        transcript = transcribe_audio(wav_path)
        self._sessions.pop(session_id, None)
        return session, transcript

    def snapshot(self, session_id: str) -> dict:
        session = self._sessions.get(session_id)
        if not session:
            return {"found": False, "session_id": session_id}
        return {
            "found": True,
            "session_id": session.session_id,
            "chunk_count": len(session.chunks),
            "sample_rate": session.sample_rate,
            "channels": session.channels,
            "sample_width": session.sample_width,
        }


@lru_cache(maxsize=1)
def get_audio_stream_store() -> AudioStreamStore:
    return AudioStreamStore()
