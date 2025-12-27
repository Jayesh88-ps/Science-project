from openai import OpenAI
import requests
import base64
import re
import wave
import io
from ..config import OPENAI_API_KEY, SARVAM_API_KEY

client = OpenAI(api_key=OPENAI_API_KEY)

def text_to_speech(text: str, output_dir: str, namuna: bool = False) -> list:
    print(f"TTS text length: {len(text)}")
    # Remove duplicate lines to avoid repetition
    lines = text.split('\n')
    unique_lines = []
    seen = set()
    for line in lines:
        stripped = line.strip()
        if stripped and stripped not in seen:
            unique_lines.append(line)
            seen.add(stripped)
    text = '\n'.join(unique_lines)
    print(f"After dedup: {len(text)} chars")
    try:
        lang_code = "mr-IN" if namuna else "en-IN"
        
        # Split text into chunks if too long
        if len(text) > 1000:
            sentences = re.split(r'(?<=[.!?])\s+', text)
            chunks = []
            current_chunk = ""
            for sentence in sentences:
                if len(current_chunk + " " + sentence) > 1000:
                    if current_chunk:
                        chunks.append(current_chunk.strip())
                    current_chunk = sentence
                else:
                    current_chunk += " " + sentence if current_chunk else sentence
            if current_chunk:
                chunks.append(current_chunk.strip())
        else:
            chunks = [text]
        
        print(f"Number of chunks: {len(chunks)}")
        audio_urls = []
        for i, chunk in enumerate(chunks):
            if not chunk.strip():
                continue
            print(f"Processing chunk: {chunk[:30]}...")
            response = requests.post(
                "https://api.sarvam.ai/text-to-speech",
                headers={
                    "api-subscription-key": SARVAM_API_KEY,
                    "Content-Type": "application/json"
                },
                json={
                    "text": chunk,
                    "target_language_code": lang_code,
                    "speaker": "abhilash",  # Male voice for teacher
                    "model": "bulbul:v2",
                    "enable_preprocessing": True  # For mixed text
                },
                timeout=15  # Increased timeout
            )
            response.raise_for_status()
            data = response.json()
            audio_base64 = data["audios"][0]
            audio_bytes = base64.b64decode(audio_base64)
            print(f"Chunk audio size: {len(audio_bytes)}")
            if len(audio_bytes) == 0:
                print("Empty audio bytes, skipping chunk")
                continue
            
            # Save each chunk as separate file
            chunk_path = f"{output_dir}/chunk_{i}.wav"
            with open(chunk_path, "wb") as f:
                f.write(audio_bytes)
            audio_urls.append(f"/static/sounds/chunk_{i}.wav")
        
        print(f"Generated {len(audio_urls)} audio chunks")
        return audio_urls
    except Exception as e:
        # Fallback to OpenAI if Sarvam fails
        print(f"Sarvam TTS failed: {e}, falling back to OpenAI")
        # For OpenAI, also chunk if needed
        if len(text) > 4000:
            text = text[:4000]
        speech = client.audio.speech.create(
            model="tts-1",
            voice="sage",
            input=text
        )
        audio_bytes = b"".join(speech.iter_bytes())
        if len(audio_bytes) == 0:
            print("Empty OpenAI audio")
            return []
        chunk_path = f"{output_dir}/fallback.wav"
        with open(chunk_path, "wb") as f:
            f.write(audio_bytes)
        return [f"/static/sounds/fallback.wav"]
