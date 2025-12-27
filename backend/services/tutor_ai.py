from ..llm_router import tutor_route
from ..prompts import load_prompt

def get_tutor_response(user_text: str, namuna_mode: bool) -> str:
    if namuna_mode:
        prompt = load_prompt("namuna_prompt.txt")
    else:
        prompt = load_prompt("base_prompt.txt")

    final_prompt = f"""
{prompt}

Student says:
{user_text}
"""

    return tutor_route(final_prompt)
