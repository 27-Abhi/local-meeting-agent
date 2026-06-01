ACTION_PROMPT_TEMPLATE = """
Extract meeting action items from the transcript.

Return valid JSON only in this format:
{{
  "actions": [
    {{
      "task": "task text",
      "owner": "name or null",
      "deadline": "date or null",
      "status": "open"
    }}
  ]
}}

If there are no action items, return {{"actions": []}}.

Transcript:
{transcript}
"""
