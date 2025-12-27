from ..llm_router import quiz_route
import json
from ..prompts import load_prompt

def generate_quiz(topic: str) -> dict:
    teacher_prompt = load_prompt("teacher_prompt.txt")
    prompt = f"""
{teacher_prompt}

Create a quiz on: {topic}

Return STRICT JSON only in this format:

{{
  "questions": [
    {{
      "question": "...",
      "options": ["A", "B", "C", "D"],
      "answer": "A"
    }}
  ]
}}
"""

    raw = quiz_route(prompt)
    return json.loads(raw)
