"""LLM provider abstraction for OpenAI and Groq."""

import logging
from typing import List, Dict, Optional

import config

logger = logging.getLogger("llm")


class LLM:
    """Unified LLM interface supporting OpenAI and Groq."""

    def __init__(self):
        self.provider = config.LLM_PROVIDER
        self._client = None
        self._init_client()

    def _init_client(self) -> None:
        if self.provider == "openai":
            from openai import OpenAI
            self._client = OpenAI(api_key=config.OPENAI_API_KEY)
            self.model = config.OPENAI_MODEL
            logger.info(f"Initialized OpenAI client with model {self.model}")
        elif self.provider == "groq":
            from groq import Groq
            self._client = Groq(api_key=config.GROQ_API_KEY)
            self.model = config.GROQ_MODEL
            logger.info(f"Initialized Groq client with model {self.model}")

    def chat(self, messages: List[Dict[str, str]], max_tokens: int = 500, temperature: float = 0.7) -> str:
        """Send messages to LLM and return reply text."""
        try:
            response = self._client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=max_tokens,
                temperature=temperature,
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            logger.error(f"LLM API error: {e}")
            raise
