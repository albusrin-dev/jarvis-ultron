import os
from pathlib import Path

class Config:
    """Manages application configuration loaded from environment variables and .env file."""

    def __init__(self, env_path: str | None = None):
        self._load_dotenv(env_path)
        
        self.assistant_name = os.getenv("JARVIS_NAME", "JARVIS")
        self.user_name = os.getenv("USER_NAME", "Sir")
        self.provider = os.getenv("JARVIS_PROVIDER", "gemini").lower()
        self.api_key = os.getenv("JARVIS_API_KEY") or os.getenv("GEMINI_API_KEY", "")
        
        default_model = "gemini-3.6-flash" if self.provider == "gemini" else "gpt-4o"
        self.model = os.getenv("JARVIS_MODEL", default_model)
        self.gemini_max_retries = int(os.getenv("GEMINI_MAX_RETRIES", "3"))
        self.gemini_retry_base = float(os.getenv("GEMINI_RETRY_BASE_DELAY", "1"))
        self.gemini_retry_backoff = float(os.getenv("GEMINI_RETRY_BACKOFF", "2"))
        self.gemini_retry_max_delay = float(os.getenv("GEMINI_RETRY_MAX_DELAY", "60"))
        self.system_prompt = os.getenv(
            "JARVIS_SYSTEM_PROMPT",
            "You are JARVIS, a highly capable, polite, and intelligent AI assistant. "
            "Assist the user efficiently and concisely."
        )

    def _load_dotenv(self, env_path: str | None = None) -> None:
        """Simple lightweight parser for .env files without requiring external library."""
        target_path = Path(env_path) if env_path else Path(__file__).resolve().parent.parent.parent / ".env"
        
        if not target_path.exists():
            return

        try:
            with open(target_path, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line or line.startswith("#") or "=" not in line:
                        continue
                    key, val = line.split("=", 1)
                    key = key.strip()
                    val = val.strip().strip("'\"")
                    if key and key not in os.environ:
                        os.environ[key] = val
        except Exception:
            pass  # Fall back to existing os.environ
