from functools import lru_cache
import os
from pathlib import Path


@lru_cache(maxsize=1)
def get_settings() -> dict[str, str]:
    base_dir = Path(__file__).resolve().parents[1]
    data_dir = Path(os.getenv("MEETING_AGENT_DATA_DIR", base_dir / "data"))
    chroma_dir = Path(os.getenv("CHROMA_DIR", data_dir / "chroma"))

    return {
        "ollama_model": os.getenv("OLLAMA_MODEL", "llama3.1"),
        "embedding_model": os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2"),
        "whisper_model": os.getenv("WHISPER_MODEL", "tiny"),
        "whisper_compute_type": os.getenv("WHISPER_COMPUTE_TYPE", "int8"),
        "data_dir": str(data_dir),
        "chroma_dir": str(chroma_dir),
        "default_audio_path": os.getenv("DEFAULT_AUDIO_PATH", "recordings/twilio.wav"),
        "teams_tenant_id": os.getenv("TEAMS_TENANT_ID", ""),
        "teams_client_id": os.getenv("TEAMS_CLIENT_ID", ""),
        "teams_client_secret": os.getenv("TEAMS_CLIENT_SECRET", ""),
        "teams_bot_app_id": os.getenv("TEAMS_BOT_APP_ID", ""),
        "teams_bot_app_password": os.getenv("TEAMS_BOT_APP_PASSWORD", ""),
        "teams_webhook_url": os.getenv("TEAMS_WEBHOOK_URL", ""),
        "teams_online_meeting_user_id": os.getenv("TEAMS_ONLINE_MEETING_USER_ID", ""),
        "teams_graph_scope": os.getenv("TEAMS_GRAPH_SCOPE", "https://graph.microsoft.com/.default"),
    }
