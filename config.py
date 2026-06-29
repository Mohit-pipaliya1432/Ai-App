import os
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_BASE_URL = "https://api.groq.com/openai/v1"

MODEL_NAME = "llama-3.1-8b-instant"

DEFAULT_TEMPERATURE = 0.3
DEFAULT_MAX_TOKENS = 600

INTENT_TEMPERATURE = 0
FACT_TEMPERATURE = 0

INTENT_MAX_TOKENS = 250
FACT_MAX_TOKENS = 350
VERIFY_MAX_TOKENS = 500

MEMORY_FILE = "storage/memory.json"