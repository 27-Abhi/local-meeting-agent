import json
import re


def extract_json_text(text: str) -> str:
    cleaned = text.strip()

    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
        cleaned = re.sub(r"\s*```$", "", cleaned)

    start_candidates = [idx for idx in [cleaned.find("{"), cleaned.find("[")] if idx != -1]
    if start_candidates:
        start = min(start_candidates)
        end = max(cleaned.rfind("}"), cleaned.rfind("]"))
        if end > start:
            return cleaned[start : end + 1]

    return cleaned


def safe_json_loads(text: str, default):
    try:
        return json.loads(extract_json_text(text))
    except json.JSONDecodeError:
        return default
