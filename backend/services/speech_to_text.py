from openai import OpenAI
from ..config import OPENAI_API_KEY
import os

client = OpenAI(api_key=OPENAI_API_KEY)

def speech_to_text(audio_file_path: str) -> str:
    if not os.path.exists(audio_file_path) or os.path.getsize(audio_file_path) == 0:
        return "No audio detected"
    
    with open(audio_file_path, "rb") as audio:
        result = client.audio.transcriptions.create(
            model="whisper-1",
            file=audio
        )
    return result.text.strip()
