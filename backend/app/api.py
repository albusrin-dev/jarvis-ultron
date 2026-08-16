from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import Config
from app.core.brain import AIBrain
from app.memory.manager import MemoryManager
from app.tools.registry import ToolRegistry

DEMO_MODE = True

app = FastAPI()

# 🔥 ADD THIS (CORS FIX)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # allow all (safe for local dev)
    allow_credentials=True,
    allow_methods=["*"],  # allow POST, OPTIONS, etc.
    allow_headers=["*"],
)

config = Config()
memory = MemoryManager()
tools = ToolRegistry()
brain = AIBrain(config, tools)

class ChatRequest(BaseModel):
    message: str


def estimate_speech_duration(text: str) -> float:
    words = len(text.split())
    words_per_sec = 2.5
    return max(1.5, min(words / words_per_sec, 8))


def get_demo_response(user_input: str) -> str:
    text = user_input.lower()

    if "wake up jarvis" in text:
        return "Welcome back. Systems stabilized. I've been monitoring your assets."
    elif "how's our business" in text:
        return "Revenue pipelines are active. Three new leads detected. One high-value opportunity awaiting your decision."
    elif "status" in text:
        return "All systems operational. No threats detected. Financial trajectory is upward."
    elif "what are you doing" in text:
        return "Monitoring market signals, optimizing workflows, and waiting for your command."
    else:
        return "Command received. Processing complete."

@app.get("/")
def root():
    return {"status": "JARVIS API ONLINE"}

@app.post("/chat")
def chat(req: ChatRequest):
    if DEMO_MODE:
        import time

        response = get_demo_response(req.message)
        time.sleep(1.2)
        return {
            "response": response,
            "duration": max(2, min(len(response) / 15, 6)),
        }

    history = memory.get_history()

    response = brain.generate_response(req.message, history)

    memory.add_user_message(req.message)
    memory.add_assistant_message(response)

    return {
        "response": response,
        "duration": estimate_speech_duration(response),
    }
