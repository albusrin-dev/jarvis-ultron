from enum import Enum
from typing import Tuple, Optional, Dict, Any


class IntentType(Enum):
    CONVERSATION = "conversation"
    DIRECT_FILESYSTEM = "direct_filesystem"
    DIRECT_TERMINAL = "direct_terminal"
    LLM_FILESYSTEM = "llm_filesystem"
    LLM_TERMINAL = "llm_terminal"


class IntentDetector:
    """Rule-based intent detector to route direct commands to tools or natural language queries to Gemini."""

    DIRECT_TERMINAL_COMMANDS = {
        "git status": "git status",
        "git log": "git log -n 5",
        "git diff": "git diff",
        "git branch": "git branch",
        "pip list": "pip list",
        "pip freeze": "pip freeze",
        "python --version": "python --version",
        "python -v": "python --version",
        "py --version": "python --version"
    }

    DIRECT_FILESYSTEM_PHRASES = [
        "list files", "ls", "dir", "show files", "list directory", "tree"
    ]

    @classmethod
    def detect_intent(cls, user_input: str) -> Tuple[IntentType, Optional[str], Optional[Dict[str, Any]]]:
        """
        Categorizes user input.
        Returns: (IntentType, transparent_announcement_message, metadata_dict)
        """
        text = user_input.strip()
        lower_text = text.lower()

        # 1. Direct Terminal Commands (Skip Gemini completely)
        if lower_text in cls.DIRECT_TERMINAL_COMMANDS:
            cmd = cls.DIRECT_TERMINAL_COMMANDS[lower_text]
            return (
                IntentType.DIRECT_TERMINAL,
                f"[Direct Execution: terminal] Running '{cmd}'...",
                {"command": cmd}
            )

        # 2. Direct Filesystem Listing (Skip Gemini completely)
        if lower_text in cls.DIRECT_FILESYSTEM_PHRASES or lower_text.startswith("ls ") or lower_text.startswith("dir "):
            target_dir = "."
            if lower_text.startswith("ls "):
                target_dir = text[3:].strip()
            elif lower_text.startswith("dir "):
                target_dir = text[4:].strip()

            return (
                IntentType.DIRECT_FILESYSTEM,
                f"[Direct Execution: filesystem] Listing directory '{target_dir}'...",
                {"directory": target_dir, "action": "list"}
            )

        # 3. Direct Read File (Skip Gemini completely)
        if lower_text.startswith("read file ") or lower_text.startswith("cat "):
            prefix_len = 10 if lower_text.startswith("read file ") else 4
            file_path = text[prefix_len:].strip()
            return (
                IntentType.DIRECT_FILESYSTEM,
                f"[Direct Execution: filesystem] Reading file '{file_path}'...",
                {"file_path": file_path, "action": "read"}
            )

        # 4. Natural Language Tool Queries (Requires Gemini LLM with tool binding)
        terminal_keywords = ["git", "pip", "terminal", "exec", "system status"]
        if any(kw in lower_text for kw in terminal_keywords):
            return (
                IntentType.LLM_TERMINAL,
                "[Using Tool: terminal] Processing request via Gemini...",
                None
            )

        filesystem_keywords = ["file", "files", "directory", "folder", "contents", "requirements.txt", "readme", ".env"]
        if any(kw in lower_text for kw in filesystem_keywords):
            return (
                IntentType.LLM_FILESYSTEM,
                "[Using Tool: filesystem] Processing request via Gemini...",
                None
            )

        # 5. General Conversation / Reasoning (Gemini without tool overhead)
        return IntentType.CONVERSATION, None, None
