from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import Config
from app.core.brain import AIBrain
from app.memory.manager import MemoryManager
from app.tools.registry import ToolRegistry

from app.demo_responses import get_demo_response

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


