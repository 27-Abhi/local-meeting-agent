from functools import lru_cache

from faster_whisper import WhisperModel

from app.config import get_settings


@lru_cache(maxsize=1)
def get_whisper_model() -> WhisperModel:
    settings = get_settings()
    model_name = settings.get("whisper_model", "tiny")
    compute_type = settings.get("whisper_compute_type", "int8")
    return WhisperModel(
        model_name,
        compute_type=compute_type,
    )

def transcribe_audio(audio_path: str):

    model = get_whisper_model()
    segments, _ = model.transcribe(audio_path)

    transcript = ""

    for segment in segments:
        transcript += segment.text + " "

    return transcript
