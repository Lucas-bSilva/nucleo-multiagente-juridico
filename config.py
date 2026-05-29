from pathlib import Path
import os
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent

DATABASE_PATH = os.getenv("DATABASE_PATH", str(BASE_DIR / "advocacia_ai.db"))

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
OPENAI_TEMPERATURE = float(os.getenv("OPENAI_TEMPERATURE", "0.2"))

LLM_PROVIDER = os.getenv("LLM_PROVIDER", "mock").lower()
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2:3b")

MOCK_LLM = os.getenv("MOCK_LLM", "true").lower() in {"1", "true", "yes", "sim"}

LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()

ESCALATION_VALUE_LIMIT = int(os.getenv("ESCALATION_VALUE_LIMIT", "20000"))