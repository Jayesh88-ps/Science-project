from openai import OpenAI
import requests
from .config import SARVAM_API_KEY, OPENAI_API_KEY

openai_client = OpenAI(api_key=OPENAI_API_KEY)

def ask_sarvam(prompt: str) -> str:
    try:
        response = requests.post(
            "https://api.sarvam.ai/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {SARVAM_API_KEY}",
                "Content-Type": "application/json"
            },
            json={
                "model": "sarvam-m",
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.6
            },
            timeout=8
        )
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"]
    except Exception as e:
        raise RuntimeError(f"Sarvam failed: {e}")


def ask_chatgpt(prompt: str) -> str:
    response = openai_client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7
    )
    return response.choices[0].message.content


def tutor_route(prompt: str) -> str:
    try:
        return ask_chatgpt(prompt)
    except Exception:
        return ask_sarvam(prompt)


def quiz_route(prompt: str) -> str:
    # quizzes ALWAYS go to ChatGPT
    return ask_chatgpt(prompt)
