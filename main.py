import json
from app.config import get_settings
from app.services.meeting_analysis import analyze_audio

response = analyze_audio(get_settings()["default_audio_path"])

print("\nTRANSCRIPT:\n")
print(response["transcript"])

print("\nTOPICS:\n")
print(json.dumps(response["topics"], indent=2))

print("\nSUMMARY:\n")
print(json.dumps(response["summary"], indent=2))

print("\nACTIONS:\n")
print(json.dumps(response["actions"], indent=2))

print("\nMEMORY:\n")
print(json.dumps(
    {
        "meeting_id": response.get("meeting_id"),
        "memory_ids": response.get("memory_ids", []),
        "source_type": response.get("source_type"),
    },
    indent=2
))
