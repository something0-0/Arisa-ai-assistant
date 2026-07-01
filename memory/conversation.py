"""Short-term conversation memory."""

import logging
from typing import Dict, List

logger = logging.getLogger("conversation_memory")


class ConversationMemory:
    """In-memory conversation history with configurable max length."""

    def __init__(self, max_messages: int = 20) -> None:
        self.max_messages = max_messages
        self._messages: List[Dict[str, str]] = []

    def add(self, role: str, content: str) -> None:
        """Add a message to conversation history."""
        self._messages.append({"role": role, "content": content})
        # Trim to keep only recent messages
        if len(self._messages) > self.max_messages:
            self._messages = self._messages[-self.max_messages:]
        logger.debug(f"Added {role} message. Total: {len(self._messages)}")

    def get(self) -> List[Dict[str, str]]:
        """Get all messages in conversation history."""
        return self._messages.copy()

    def clear(self) -> None:
        """Clear all conversation history."""
        self._messages = []
        logger.info("Conversation memory cleared.")

    def close(self) -> None:
        """Cleanup (no-op for in-memory)."""
        pass
