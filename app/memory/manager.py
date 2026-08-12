import json
from pathlib import Path
from typing import List, Dict, Any, Union

class MemoryManager:
    """Manages short-term conversation history and JSON persistent storage."""

    def __init__(self, max_history: int = 20, storage_file: Union[str, Path] | None = None):
        self.max_history = max_history
        if storage_file:
            self.storage_file = Path(storage_file)
        else:
            self.storage_file = Path(__file__).resolve().parent.parent.parent / "data" / "history.json"
        
        self._conversation_history: List[Dict[str, str]] = []
        self._load_from_file()

    def add_user_message(self, content: str) -> None:
        """Append user message to context and save to persistent storage."""
        self._conversation_history.append({"role": "user", "content": content})
        self._trim_history()
        self._save_to_file()

    def add_assistant_message(self, content: str) -> None:
        """Append assistant message to context and save to persistent storage."""
        self._conversation_history.append({"role": "assistant", "content": content})
        self._trim_history()
        self._save_to_file()

    def get_history(self) -> List[Dict[str, str]]:
        """Retrieve recent conversation history."""
        return list(self._conversation_history)

    def clear_history(self) -> None:
        """Clear conversation history both in-memory and on disk."""
        self._conversation_history.clear()
        self._save_to_file()

    def _trim_history(self) -> None:
        """Keep history within max allowed bounds."""
        if len(self._conversation_history) > self.max_history:
            self._conversation_history = self._conversation_history[-self.max_history:]

    def _load_from_file(self) -> None:
        """Load history from JSON persistent storage if file exists."""
        if not self.storage_file.exists():
            return
        
        try:
            with open(self.storage_file, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, list):
                    self._conversation_history = data
                    self._trim_history()
        except Exception:
            self._conversation_history = []

    def _save_to_file(self) -> None:
        """Save history to JSON persistent storage."""
        try:
            self.storage_file.parent.mkdir(parents=True, exist_ok=True)
            with open(self.storage_file, "w", encoding="utf-8") as f:
                json.dump(self._conversation_history, f, indent=2, ensure_ascii=False)
        except Exception:
            pass
