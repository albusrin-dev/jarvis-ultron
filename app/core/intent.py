from enum import Enum
import re
from typing import Tuple, Optional, Dict, Any


class IntentType(Enum):
    CONVERSATION = "conversation"
    DIRECT_FILESYSTEM = "direct_filesystem"
    DIRECT_TERMINAL = "direct_terminal"
    LLM_FILESYSTEM = "llm_filesystem"
    LLM_TERMINAL = "llm_terminal"


class IntentDetector:
    """Deterministically route direct commands and simple file requests to tools."""

    DIRECT_FILESYSTEM_PHRASES = [
        "list files", "ls", "dir", "show files", "list directory", "tree"
    ]

    FILESYSTEM_LIST_PATTERN = re.compile(
        r"^(?:list|show)\s+(?:the\s+)?(?:files|directory|folder)"
        r"(?:\s+(?:in|inside|at)\s+(.+))?$|^tree(?:\s+(.+))?$",
        re.IGNORECASE,
    )

    @classmethod
    def detect_intent(cls, user_input: str) -> Tuple[IntentType, Optional[str], Optional[Dict[str, Any]]]:
        """
        Categorizes user input.
        Returns: (IntentType, transparent_announcement_message, metadata_dict)
        """
        text = user_input.strip()
        lower_text = text.lower()

        # 1. Direct terminal commands always bypass Gemini.
        if re.match(r"^(git|pip|dir|ls)(?:\s|$)", lower_text):
            cmd = text
            return (
                IntentType.DIRECT_TERMINAL,
                f"[Direct Execution: terminal] Running '{cmd}'...",
                {"command": cmd}
            )

        # 2. Simple filesystem listings bypass Gemini.
        filesystem_list_match = cls.FILESYSTEM_LIST_PATTERN.match(text)
        if lower_text in cls.DIRECT_FILESYSTEM_PHRASES or filesystem_list_match:
            target_dir = next(
                (group for group in filesystem_list_match.groups() if group), "."
            ) if filesystem_list_match else "."

            return (
                IntentType.DIRECT_FILESYSTEM,
                f"[Direct Execution: filesystem] Listing directory '{target_dir}'...",
                {"directory": target_dir, "action": "list"}
            )

        # 3. Direct Read File (Skip Gemini completely)
        if lower_text.startswith(("read file ", "show file ", "cat ")):
            prefix_len = 10 if lower_text.startswith("read file ") else 10 if lower_text.startswith("show file ") else 4
            file_path = text[prefix_len:].strip()
            return (
                IntentType.DIRECT_FILESYSTEM,
                f"[Direct Execution: filesystem] Reading file '{file_path}'...",
                {"file_path": file_path, "action": "read"}
            )

        # 4. Natural-language questions, reasoning, and summaries use Gemini.
        return IntentType.CONVERSATION, None, None
