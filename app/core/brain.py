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
        Processes user input with optimized intent routing.
        Direct commands execute tools immediately (skipping Gemini API completely).
        Natural language queries use Gemini with tool binding or chat reasoning.
        """
        intent, announcement, meta = IntentDetector.detect_intent(user_input)

        # 1. Direct Terminal Execution (0 Gemini API calls)
        if intent == IntentType.DIRECT_TERMINAL and self.tool_registry:
            cmd = meta.get("command", user_input) if meta else user_input
            try:
                result = self.tool_registry.execute("execute_command", command=cmd)
                return f"{announcement}\n\n{result}"
            except Exception as e:
                return f"{announcement}\n\nError executing command: {str(e)}"

        # 2. Direct Filesystem Execution (0 Gemini API calls)
        if intent == IntentType.DIRECT_FILESYSTEM and self.tool_registry:
            action = meta.get("action", "list") if meta else "list"
            try:
                if action == "read":
                    file_path = meta.get("file_path", "") if meta else ""
                    result = self.tool_registry.execute("read_file", file_path=file_path)
                else:
                    directory = meta.get("directory", ".") if meta else "."
                    result = self.tool_registry.execute("list_files", directory=directory)
                return f"{announcement}\n\n{result}"
            except Exception as e:
                return f"{announcement}\n\nError executing filesystem action: {str(e)}"

        # 3. LLM Processing for Natural Language or General Conversation
        if self.config.provider == "gemini" and self.config.api_key:
            response = self._call_gemini_api(user_input, conversation_history, intent)
        elif self.config.provider in ("openai", "custom") and self.config.api_key:
            response = self._call_openai_api(user_input, conversation_history)
        else:
            response = self._mock_response(user_input, intent)

        if intent in (IntentType.LLM_FILESYSTEM, IntentType.LLM_TERMINAL) and announcement:
            return f"{announcement}\n\n{response}"
        return response

    def _call_gemini_api(self, user_input: str, conversation_history: List[Dict[str, str]], intent: IntentType = IntentType.CONVERSATION) -> str:
        """Call Gemini API using official google-genai SDK, retrying on 429 errors."""
        from google import genai
        from google.genai import types
        from google.genai import errors

        client = genai.Client(api_key=self.config.api_key)
        
        contents = []
        for msg in conversation_history:
            role = "user" if msg["role"] == "user" else "model"
            contents.append(types.Content(
                role=role,
                parts=[types.Part.from_text(text=msg["content"])]
            ))
        
        contents.append(types.Content(
            role="user",
            parts=[types.Part.from_text(text=user_input)]
        ))
        
        # Attach tools only for natural language tool intents
        tools = None
        if intent in (IntentType.LLM_FILESYSTEM, IntentType.LLM_TERMINAL) and self.tool_registry:
            tools = self.tool_registry.get_functions()

        config_kwargs = {"system_instruction": self.config.system_prompt}
        if tools:
            config_kwargs["tools"] = tools

        config = types.GenerateContentConfig(**config_kwargs)

        max_attempts = self.config.gemini_max_retries + 1
        try:
            for attempt in range(1, max_attempts + 1):
                try:
                    response = client.models.generate_content(
                        model=self.config.model,
                        contents=contents,
                        config=config
                    )
                    
                    return response.text.strip() if response and response.text else ""
                except errors.ClientError as e:
                    if getattr(e, "code", None) == 429 and attempt < max_attempts:
                        delay = min(self.config.gemini_retry_base * (self.config.gemini_retry_backoff ** (attempt - 1)),
                                    self.config.gemini_retry_max_delay)
                        time.sleep(delay + random.uniform(0, 1))
                        continue
                    raise
        except Exception as e:
            err_str = str(e)
            if intent == IntentType.LLM_TERMINAL and self.tool_registry:
                cmd = "git status"
                for kw in ["git status", "git log", "git diff", "git branch", "pip list", "pip freeze", "dir", "ls"]:
                    if kw in user_input.lower():
                        cmd = kw
                        break
                try:
                    res = self.tool_registry.execute("execute_command", command=cmd)
                    return f"(API Note: {err_str})\n\nTerminal Output ({cmd}):\n{res}"
                except Exception:
                    return f"[{self.config.assistant_name} Gemini API Error]: {err_str}"
            elif intent == IntentType.LLM_FILESYSTEM and self.tool_registry:
                try:
                    res = self.tool_registry.execute("list_files", directory=".")
                    return f"(API Note: {err_str})\n\nWorkspace Files:\n{res}"
                except Exception:
                    return f"[{self.config.assistant_name} Gemini API Error]: {err_str}"
            return f"[{self.config.assistant_name} Gemini API Error]: {err_str}"

    def _call_openai_api(self, user_input: str, conversation_history: List[Dict[str, str]]) -> str:
        """Call an OpenAI-compatible API endpoint using standard library urllib."""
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
            req = urllib.request.Request(url, data=json.dumps(payload).encode('utf-8'), headers=headers)
            with urllib.request.urlopen(req, timeout=15) as response:
                res_data = json.loads(response.read().decode('utf-8'))
                return res_data["choices"][0]["message"]["content"].strip()
        except urllib.error.HTTPError as e:
            return f"[{self.config.assistant_name} API Error]: HTTP {e.code} - {e.reason}"
        except Exception as e:
            return f"[{self.config.assistant_name} API Error]: {str(e)}"

    def _mock_response(self, user_input: str, intent: IntentType = IntentType.CONVERSATION) -> str:
        """Provides a helpful local response when operating without external API keys."""
        text = user_input.strip().lower()

        if intent == IntentType.LLM_TERMINAL and self.tool_registry:
            cmd = "git status"
            for kw in ["git status", "git log", "git diff", "git branch", "pip list", "pip freeze", "dir", "ls"]:
                if kw in user_input.lower():
                    cmd = kw
                    break
            try:
                res = self.tool_registry.execute("execute_command", command=cmd)
                return f"Terminal Output ({cmd}):\n{res}"
            except Exception as e:
                return f"Tool execution failed: {str(e)}"

        if intent == IntentType.LLM_FILESYSTEM and self.tool_registry:
            try:
                res = self.tool_registry.execute("list_files", directory=".")
                return f"Workspace Files:\n{res}"
            except Exception as e:
                return f"Tool execution failed: {str(e)}"

        if any(w in text for w in ["hello", "hi", "hey"]):
            return f"Hello, {self.config.user_name}. How may I assist you today?"
        elif "who are you" in text:
            return f"I am {self.config.assistant_name}, your personal AI assistant."
        elif "status" in text or "system" in text:
            return (f"All systems operational, {self.config.user_name}. "
                    f"Provider mode: '{self.config.provider}'. Core brain online.")
        elif "time" in text or "date" in text:
            from datetime import datetime
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            return f"The current system time is {now}, {self.config.user_name}."
        else:
            return (f"I have received your request, {self.config.user_name}: '{user_input}'.\n"
                    f"(Note: Provider is currently set to '{self.config.provider}'. "
                    f"Set JARVIS_PROVIDER=openai and JARVIS_API_KEY in .env to connect to live LLM APIs.)")
