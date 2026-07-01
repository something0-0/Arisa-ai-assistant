"""Centralized configuration with validation and security."""

import os
import logging
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv

# Load .env early
load_dotenv()

# Setup logging
logging.basicConfig(
    level=getattr(logging, os.getenv("LOG_LEVEL", "INFO").upper()),
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("config")

# Base paths
BASE_DIR: Path = Path(__file__).resolve().parent
DATA_DIR: Path = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

# LLM Provider
LLM_PROVIDER: str = os.getenv("LLM_PROVIDER", "groq").lower()
if LLM_PROVIDER not in {"openai", "groq"}:
    raise ValueError(f"Invalid LLM_PROVIDER: {LLM_PROVIDER}. Must be 'openai' or 'groq'.")

# Secure API key loading
GROQ_API_KEY: Optional[str] = os.getenv("GROQ_API_KEY")
OPENAI_API_KEY: Optional[str] = os.getenv("OPENAI_API_KEY")

if LLM_PROVIDER == "groq" and not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY is required when LLM_PROVIDER=groq. Set it in .env")
if LLM_PROVIDER == "openai" and not OPENAI_API_KEY:
    raise ValueError("OPENAI_API_KEY is required when LLM_PROVIDER=openai. Set it in .env")

# Model selection
GROQ_MODEL: str = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")
OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

# Memory
CHROMA_PERSIST_DIR: str = os.getenv("CHROMA_PERSIST_DIR", str(DATA_DIR / "chroma"))
EMBEDDING_MODEL: str = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")

# API Server
API_HOST: str = os.getenv("API_HOST", "127.0.0.1")
API_PORT: int = int(os.getenv("API_PORT", "8000"))
API_KEY: str = os.getenv("API_KEY", "change-this-secret")

if API_KEY in ("change-this-secret", "change-this-to-a-secure-random-secret", ""):
    logger.warning("API_KEY is using default/empty value. Set a secure key in .env!")

# Voice
TTS_RATE: int = int(os.getenv("TTS_RATE", "175"))
STT_ENGINE: str = os.getenv("STT_ENGINE", "whisper")
WHISPER_MODEL: str = os.getenv("WHISPER_MODEL", "base")
WAKE_WORD: str = os.getenv("WAKE_WORD", "hey assistant")

# Personality
PERSONALITY_FILE: Path = Path(os.getenv("PERSONALITY_FILE", str(DATA_DIR / "personality.json")))

logger.info(f"Config loaded. Provider: {LLM_PROVIDER}")
