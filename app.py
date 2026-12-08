from pathlib import Path
from typing import Literal

from fastapi import FastAPI
from fastapi.responses import HTMLResponse

from backend.app.demo_responses import get_demo_response

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)


@app.get("/", response_class=HTMLResponse)
def index():
    return Path(__file__).with_name("guided-demo.html").read_text(encoding="utf-8")


@app.get("/prompt/{prompt}")
def respond(prompt: Literal["Wake up JARVIS", "Status", "What are you doing"]):
    return {"reply": get_demo_response(prompt)}
