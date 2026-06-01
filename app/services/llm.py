try:
    from langchain_ollama import ChatOllama
except ImportError:  # pragma: no cover - fallback for older environments
    from langchain_community.chat_models import ChatOllama
from dotenv import load_dotenv
import os

from app.config import get_settings

load_dotenv()

settings = get_settings()

llm = ChatOllama(
    model=os.getenv("OLLAMA_MODEL", settings["ollama_model"]),
    temperature=0
)
