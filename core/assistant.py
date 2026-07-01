"""Main AI Assistant that ties everything together."""

import logging
from typing import Any, Dict, List

from core.llm import LLM
from core.personality import Personality
from memory.vector_store import VectorMemory
from memory.conversation import ConversationMemory

logger = logging.getLogger("assistant")


class AIAssistant:
    def __init__(self) -> None:
        logger.info("Booting AI Assistant...")
        self.personality = Personality()
        self.llm = LLM()
        self.long_term = VectorMemory()
        self.short_term = ConversationMemory()
        logger.info(f"Ready. I'm {self.personality.name}.")

    def ask(self, user_message: str, use_memory: bool = True) -> str:
        if not user_message or not user_message.strip():
            return "I didn't catch that. Could you say something?"
        if len(user_message) > 4000:
            logger.warning(f"Message too long ({len(user_message)} chars), truncating.")
            user_message = user_message[:4000]

        messages: List[Dict[str, str]] = [
            {"role": "system", "content": self.personality.system_prompt}
        ]

        recalled: List[str] = []
        if use_memory:
            try:
                recalled = self.long_term.query(user_message, n_results=3)
            except Exception as e:
                logger.error(f"Memory recall failed: {e}")

        if recalled:
            context = "\n".join(f"- {m}" for m in recalled)
            messages.append({
                "role": "system",
                "content": f"Relevant past context:\n{context}"
            })

        # FIX: Add user message BEFORE LLM call
        self.short_term.add("user", user_message)
        messages.extend(self.short_term.get())

        try:
            reply = self.llm.chat(
                messages,
                max_tokens=self.personality.max_response_length
            )
        except Exception as e:
            logger.error(f"LLM call failed: {e}")
            return "I'm having trouble thinking right now. Please try again."

        self.short_term.add("assistant", reply)
        return reply

    def remember(self, fact: str) -> bool:
        if not fact or not fact.strip():
            logger.warning("Empty fact provided to remember()")
            return False
        try:
            self.long_term.add(fact, metadata={"type": "fact"})
            logger.info(f"Remembered: {fact[:50]}...")
            return True
        except Exception as e:
            logger.error(f"Failed to remember fact: {e}")
            return False

    def recall(self, query: str, n: int = 5) -> List[str]:
        try:
            return self.long_term.query(query, n_results=n)
        except Exception as e:
            logger.error(f"Recall failed: {e}")
            return []

    def clear_memory(self, scope: str = "short") -> None:
        if scope in ("short", "all"):
            self.short_term.clear()
            logger.info("Short-term memory cleared.")
        if scope in ("long", "all"):
            self.long_term.clear()
            logger.info("Long-term memory cleared.")

    def status(self) -> Dict[str, Any]:
        return {
            "name": self.personality.name,
            "llm_provider": self.llm.provider,
            "short_term_messages": len(self.short_term.get()),
            "long_term_memories": self.long_term.count(),
            "personality": self.personality.to_dict(),
        }

    def close(self) -> None:
        logger.info("Shutting down AI Assistant...")
        try:
            self.long_term.close()
            self.short_term.close()
        except Exception as e:
            logger.error(f"Error during shutdown: {e}")
        logger.info("Shutdown complete.")
