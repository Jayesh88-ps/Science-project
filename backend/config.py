import os
from dotenv import load_dotenv

load_dotenv()

# API KEYS
SARVAM_API_KEY = os.getenv("SARVAM_API_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
SERPAPI_API_KEY = os.getenv("SERPAPI_API_KEY")

# MODES
DEFAULT_LANGUAGE = "maringlish"  # marathi + english mix
NAMUNA_MODE_DEFAULT = True

# QUIZ SETTINGS
QUIZ_QUESTION_COUNT = 5

# FALLBACK
SARVAM_TIMEOUT_SECONDS = 8
