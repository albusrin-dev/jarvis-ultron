from typing import List, Dict, Any

class MemoryManager:
    """Manages short-term conversation history and long-term memory hooks."""

    def __init__(self, max_history: int = 20):
        self.max_history = max_history
        self._conversation_history: List[Dict[str, str]] = []

    def add_user_message(self, content: str) -> None:
        """Append user message to context."""
        self._conversation_history.append({"role": "user", "content": content})
        self._trim_history()

    def add_assistant_message(self, content: str) -> None:
        """Append assistant message to context."""
        self._conversation_history.append({"role": "assistant", "content": content})
        self._trim_history()

    def get_history(self) -> List[Dict[str, str]]:
        """Retrieve recent conversation history."""
        return list(self._conversation_history)

    def clear_history(self) -> None:
        """Clear short-term conversation history."""
        self._conversation_history.clear()

    def _trim_history(self) -> None:
        """Keep history within max allowed bounds."""
        if len(self._conversation_history) > self.max_history:
            self._conversation_history = self._conversation_history[-self.max_history:]
