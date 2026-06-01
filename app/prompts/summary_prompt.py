SUMMARY_PROMPT_TEMPLATE = """
Create concise meeting notes from the transcript.

Return valid JSON only in this format:
{{
  "summary": "short summary",
  "decisions": ["decision 1"],
  "blockers": ["blocker 1"],
  "next_steps": ["next step 1"]
}}

Transcript:
{transcript}
"""
