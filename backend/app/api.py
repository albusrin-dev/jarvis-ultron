from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import Config
from app.core.brain import AIBrain
from app.memory.manager import MemoryManager
from app.tools.registry import ToolRegistry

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

@app.get("/")
def root():
    return {"status": "JARVIS API ONLINE"}

@app.post("/chat")
def chat(req: ChatRequest):
    history = memory.get_history()

    response = brain.generate_response(req.message, history)

    memory.add_user_message(req.message)
    memory.add_assistant_message(response)

    return {"response": response}