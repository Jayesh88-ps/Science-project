from fastapi import FastAPI, UploadFile, File
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from backend.services.speech_to_text import speech_to_text
from backend.services.text_to_speech import text_to_speech
from backend.services.tutor_ai import get_tutor_response
from backend.services.quiz_ai import generate_quiz
from pydantic import BaseModel
import uuid
import os
import requests
import uuid
import os
import requests
from backend.config import SERPAPI_API_KEY

def fetch_images(query):
    if not SERPAPI_API_KEY:
        print("SERPAPI_API_KEY not set")
        return []
    print(f"Fetching images for query: {query}")
    try:
        response = requests.get(f"https://serpapi.com/search.json?engine=google_images&q={query}&num=6&api_key={SERPAPI_API_KEY}")
        print(f"Response status: {response.status_code}")
        data = response.json()
        images = [img['original'] for img in data.get('images_results', [])[:6]]
        print(f"Found {len(images)} images")
        return images
    except Exception as e:
        print(f"Error fetching images: {e}")
        return []

def extract_topic(text):
    text = text.lower()
    keywords = ['explain', 'samajh', 'show', 'diagram', 'photo', 'image', 'tell me about', 'what is']
    for kw in keywords:
        if kw in text:
            parts = text.split(kw, 1)  # Split only once
            if len(parts) > 1:
                topic = parts[1].strip()
                # Remove common filler words
                common = ['me', 'the', 'a', 'an', 'is', 'are', 'can', 'you', 'please', 'how', 'why', 'when', 'where', 'about']
                words = topic.split()
                topic_words = [w for w in words if w not in common][:5]  # Take first 5 relevant words
                return ' '.join(topic_words) or topic
    return text

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory="static"), name="static")
app.mount("/frontend", StaticFiles(directory="frontend"), name="frontend")

class QuizRequest(BaseModel):
    topic: str

@app.post("/talk")
async def talk(audio: UploadFile = File(...), namuna: bool = True):
    audio_id = str(uuid.uuid4())
    audio_path = f"temp_{audio_id}.webm"
    with open(audio_path, "wb") as f:
        f.write(await audio.read())

    text = speech_to_text(audio_path)
    images = []
    if any(word in text.lower() for word in ['explain', 'samajh', 'show', 'diagram', 'photo', 'image', 'tell me about', 'what is']):
        query = extract_topic(text)
        print(f"Extracted topic: '{query}'")
        images = fetch_images(query)
    print(f"Text: {text}")
    print(f"Images found: {len(images)}")
    if images:
        print(f"Image URLs: {images[:2]}...")  # Log first 2
    reply = get_tutor_response(text, namuna_mode=namuna)
    # Split response into two paragraphs: first for Sarvam TTS, second for ChatGPT TTS
    if "-------------------------" in reply:
        parts = reply.split("-------------------------", 1)
        sarvam_text = parts[0].strip()
        chatgpt_text = parts[1].strip()
        reply = sarvam_text + "\n\n-------------------------\n\n" + chatgpt_text  # Keep full for display
    else:
        sarvam_text = reply
        chatgpt_text = ''
    print(f"Sarvam TTS text: {sarvam_text[:200]}...")
    print(f"ChatGPT TTS text: {chatgpt_text[:200]}...")
    audio_dir = "static/sounds"
    os.makedirs(audio_dir, exist_ok=True)
    # Generate Sarvam audio for first para
    sarvam_urls = text_to_speech(sarvam_text, audio_dir, namuna=True) if sarvam_text else []
    # Generate ChatGPT audio for second para
    chatgpt_urls = text_to_speech(chatgpt_text, audio_dir, namuna=False) if chatgpt_text else []
    audio_urls = sarvam_urls + chatgpt_urls
    print(f"Generated audio URLs: {audio_urls}")
    audio_url = ','.join(audio_urls) if audio_urls else ''

    # Cleanup temp audio
    os.remove(audio_path)

    return {
        "text": reply,
        "audio": ','.join(audio_urls) if audio_urls else '',  # Comma-separated string
        "images": images
    }

@app.post("/quiz")
async def quiz(request: QuizRequest):
    return generate_quiz(request.topic)
