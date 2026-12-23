"""FastAPI service for the chatbot."""
from __future__ import annotations

from collections import OrderedDict
from pathlib import Path
from typing import Annotated

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, StringConstraints

from .engine import Chatbot, Session

app = FastAPI(title="Weebo Chatbot")
bot = Chatbot()
sessions: OrderedDict[str, Session] = OrderedDict()
MAX_SESSIONS = 1000


class ChatRequest(BaseModel):
    session_id: str = Field(min_length=8, max_length=64)
    message: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=500)]


def get_session(sid: str) -> Session:
    if sid not in sessions:
        sessions[sid] = Session()
        if len(sessions) > MAX_SESSIONS:
            sessions.popitem(last=False)  # drop the oldest
    sessions.move_to_end(sid)
    return sessions[sid]


@app.get("/api/topics")
def topics():
    return {"intro": bot.intro, "suggestions": bot.default_suggestions}


@app.post("/api/chat")
def chat(req: ChatRequest):
    s = get_session(req.session_id)
    r = bot.respond(req.message, s)
    return {"reply": r.text, "intent": r.intent, "confidence": r.confidence, "matched": r.matched,
            "suggestions": r.suggestions, "memory": {"name": s.name, "turns": s.turns}}


app.mount("/", StaticFiles(directory=Path(__file__).parent / "static", html=True), name="static")
