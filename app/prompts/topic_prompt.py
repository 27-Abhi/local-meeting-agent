TOPIC_PROMPT_TEMPLATE = """
Extract the main meeting topics from the transcript.

Return valid JSON only in this format:
{{
  "topics": ["topic 1", "topic 2"]
}}

Transcript:
{transcript}
"""
