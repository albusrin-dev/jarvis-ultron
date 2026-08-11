import json
import urllib.request
import urllib.error
from typing import Dict, Any, List
from app.core.config import Config

class AIBrain:
    """The central intelligence processing engine for JARVIS."""

    def __init__(self, config: Config):
        self.config = config

    def generate_response(self, user_input: str, conversation_history: List[Dict[str, str]]) -> str:
        """
        Processes user input along with conversation history and produces an AI response.
        If an API provider and key are configured, attempts API call.
        Otherwise falls back gracefully to local conversational mode.
        """
        if self.config.provider == "gemini" and self.config.api_key:
            return self._call_gemini_api(user_input, conversation_history)
        elif self.config.provider in ("openai", "custom") and self.config.api_key:
            return self._call_openai_api(user_input, conversation_history)
        
        # Default local / mock fallback for offline or unconfigured mode
        return self._mock_response(user_input)

    def _call_gemini_api(self, user_input: str, conversation_history: List[Dict[str, str]]) -> str:
        """Call Gemini API using official google-genai SDK."""
        try:
            from google import genai
            from google.genai import types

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
            
            config = types.GenerateContentConfig(
                system_instruction=self.config.system_prompt
            )
            
            response = client.models.generate_content(
                model=self.config.model,
                contents=contents,
                config=config
            )
            
            return response.text.strip() if response and response.text else ""
        except Exception as e:
            return f"[{self.config.assistant_name} Gemini API Error]: {str(e)}"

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

    def _mock_response(self, user_input: str) -> str:
        """Provides a helpful local response when operating without external API keys."""
        text = user_input.strip().lower()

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
