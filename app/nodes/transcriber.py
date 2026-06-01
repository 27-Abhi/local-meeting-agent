from app.services.whisper_service import transcribe_audio

def transcriber_node(state):

    transcript = transcribe_audio(
        state["audio_path"]
    )

    return {
        "transcript": transcript
    }
