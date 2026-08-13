import json
import random
import time
import urllib.request
import urllib.error
from typing import Dict, Any, List, Optional

from app.core.config import Config
from app.tools.registry import ToolRegistry
from app.core.intent import IntentDetector, IntentType


class AIBrain:
    """The central intelligence processing engine for JARVIS."""

    def __init__(self, config: Config, tool_registry: Optional[ToolRegistry] = None):
        self.config = config
        self.tool_registry = tool_registry

    def generate_response(self, user_input: str, conversation_history: List[Dict[str, str]]) -> str:
        """
        Main router:
        - Direct commands → tools (0 API calls)
        - Natural language → LLM or fallback
        """
        intent, announcement, meta = IntentDetector.detect_intent(user_input)

        # 🔥 1. DIRECT TERMINAL (NO API)
        if intent == IntentType.DIRECT_TERMINAL and self.tool_registry:
            cmd = meta.get("command", user_input) if meta else user_input
            try:
                result = self.tool_registry.execute("execute_command", command=cmd)
                return f"{announcement}\n\n{result}"
            except Exception as e:
                return f"{announcement}\n\nError: {str(e)}"

        # 🔥 2. DIRECT FILESYSTEM (NO API)
        if intent == IntentType.DIRECT_FILESYSTEM and self.tool_registry:
            action = meta.get("action", "list") if meta else "list"
            try:
                if action == "read":
                    file_path = meta.get("file_path", "")
                    result = self.tool_registry.execute("read_file", file_path=file_path)
                else:
                    directory = meta.get("directory", ".")
                    result = self.tool_registry.execute("list_files", directory=directory)

                return f"{announcement}\n\n{result}"
            except Exception as e:
                return f"{announcement}\n\nError: {str(e)}"

        # 🔥 3. LLM OR FALLBACK
        if self.config.provider == "gemini" and self.config.api_key:
            return self._call_gemini_api(user_input, conversation_history, intent)

        elif self.config.provider in ("openai", "custom") and self.config.api_key:
            return self._call_openai_api(user_input, conversation_history)

        else:
            return self._mock_response(user_input, intent)

    # =========================================================
    # 🔥 GEMINI (WITH QUOTA + RETRY + FALLBACK)
    # =========================================================
    def _call_gemini_api(
        self,
        user_input: str,
        conversation_history: List[Dict[str, str]],
        intent: IntentType
    ) -> str:
        try:
            from google import genai
            from google.genai import types
            from google.genai import errors
        except ImportError:
            return "[JARVIS]: Gemini SDK not installed."

        client = genai.Client(api_key=self.config.api_key)

        contents = []

        # conversation history
        for msg in conversation_history:
            role = "user" if msg["role"] == "user" else "model"
            contents.append(
                types.Content(
                    role=role,
                    parts=[types.Part.from_text(text=msg["content"])]
                )
            )

        # new message
        contents.append(
            types.Content(
                role="user",
                parts=[types.Part.from_text(text=user_input)]
            )
        )

        config = types.GenerateContentConfig(
            system_instruction=self.config.system_prompt
        )

        try:
            response = client.models.generate_content(
                model=self.config.model,
                contents=contents,
                config=config
            )

            if response and response.text:
                return response.text.strip()

            return "[JARVIS]: Empty response from model."

        except Exception as e:
            err = str(e)

            # 🚨 HANDLE QUOTA EXCEEDED (YOUR CURRENT ISSUE)
            if "429" in err or "RESOURCE_EXHAUSTED" in err:
                return self._handle_quota_fallback(user_input, intent, err)

            return f"[JARVIS Gemini Error]: {err}"

    # =========================================================
    # 🔥 QUOTA FALLBACK (CRITICAL FOR DEMO)
    # =========================================================
    def _handle_quota_fallback(self, user_input: str, intent: IntentType, err: str) -> str:
        """
        When Gemini quota is exhausted:
        - DO NOT crash
        - DO NOT expose ugly error
        - STILL feel intelligent
        """

        # try tool fallback first
        if intent == IntentType.LLM_TERMINAL and self.tool_registry:
            try:
                result = self.tool_registry.execute("execute_command", command="git status")
                return f"(Local fallback)\n\n{result}"
            except:
                pass

        if intent == IntentType.LLM_FILESYSTEM and self.tool_registry:
            try:
                result = self.tool_registry.execute("list_files", directory=".")
                return f"(Local fallback)\n\n{result}"
            except:
                pass

        # 🔥 SMART HUMAN-LIKE FALLBACK (IMPORTANT FOR IMPRESSION)
        return (
            "I'm currently running in limited mode due to API usage limits.\n\n"
            "However, I’m still operational locally.\n"
            "You can:\n"
            "- Run terminal commands\n"
            "- Explore files\n"
            "- Continue basic interaction\n\n"
            "Try again shortly, or proceed with local commands."
        )

    # =========================================================
    # 🔥 OPENAI COMPATIBLE
    # =========================================================
    def _call_openai_api(self, user_input: str, conversation_history: List[Dict[str, str]]) -> str:
        url = "https://api.openai.com/v1/chat/completions"

        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.config.api_key}"
        }

        messages = [{"role": "system", "content": self.config.system_prompt}]
        messages.extend(conversation_history)
        messages.append({"role": "user", "content": user_input})

        payload = {
            "model": self.config.model,
            "messages": messages,
            "temperature": 0.7
        }

        try:
            req = urllib.request.Request(
                url,
                data=json.dumps(payload).encode("utf-8"),
                headers=headers
            )

            with urllib.request.urlopen(req, timeout=15) as response:
                res_data = json.loads(response.read().decode("utf-8"))
                return res_data["choices"][0]["message"]["content"].strip()

        except urllib.error.HTTPError as e:
            return f"[API Error]: HTTP {e.code}"
        except Exception as e:
            return f"[API Error]: {str(e)}"

    # =========================================================
    # 🔥 LOCAL MOCK (NO API)
    # =========================================================
    def _mock_response(self, user_input: str, intent: IntentType) -> str:
        text = user_input.lower()

        if "hello" in text:
            return f"Hello, {self.config.user_name}. How can I assist you?"

        if "who are you" in text:
            return f"I am {self.config.assistant_name}, your AI assistant."

        if "time" in text:
            from datetime import datetime
            return datetime.now().strftime("Current time: %Y-%m-%d %H:%M:%S")

        return f"I received: '{user_input}' (running in local mode)"