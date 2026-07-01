"""AI personality loader with validation and defaults."""

import json
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional

from config import PERSONALITY_FILE

logger = logging.getLogger("personality")

DEFAULT_PERSONALITY: Dict[str, Any] = {
    "name": "Aria",
    "description": "A helpful AI assistant.",
    "system_prompt": "You are a helpful AI assistant.",
    "greeting": "Hello! How can I help?",
    "farewell": "Goodbye!",
    "traits": ["helpful"],
    "voice_tone": "friendly",
    "max_response_length": 500,
}

REQUIRED_FIELDS = {"name", "system_prompt", "greeting", "farewell"}


class Personality:
    def __init__(self, path: Optional[Path] = None) -> None:
        self.path: Path = path or PERSONALITY_FILE
        self.data: Dict[str, Any] = self._load()
        self._validate()

    def _load(self) -> Dict[str, Any]:
        if not self.path.exists():
            logger.info(f"No personality file at {self.path}, using defaults.")
            return DEFAULT_PERSONALITY.copy()
        try:
            with open(self.path, "r", encoding="utf-8") as f:
                loaded = json.load(f)
                merged = {**DEFAULT_PERSONALITY, **loaded}
                logger.info(f"Loaded personality: {merged['name']}")
                return merged
        except Exception as e:
            logger.error(f"Failed to load personality: {e}. Using defaults.")
            return DEFAULT_PERSONALITY.copy()

    def _validate(self) -> None:
        missing = REQUIRED_FIELDS - set(self.data.keys())
        if missing:
            logger.warning(f"Missing fields {missing}, using defaults.")
            for field in missing:
                self.data[field] = DEFAULT_PERSONALITY[field]

    @property
    def system_prompt(self) -> str:
        return self.data["system_prompt"]

    @property
    def name(self) -> str:
        return self.data["name"]

    @property
    def greeting(self) -> str:
        return self.data["greeting"]

    @property
    def farewell(self) -> str:
        return self.data["farewell"]

    @property
    def description(self) -> str:
        return self.data.get("description", "")

    @property
    def traits(self) -> List[str]:
        return self.data.get("traits", [])

    @property
    def voice_tone(self) -> str:
        return self.data.get("voice_tone", "friendly")

    @property
    def max_response_length(self) -> int:
        return self.data.get("max_response_length", 500)

    def to_dict(self) -> Dict[str, Any]:
        return self.data.copy()
