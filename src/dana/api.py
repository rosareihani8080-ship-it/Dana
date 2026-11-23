import os

from dotenv import load_dotenv
from fastapi import FastAPI
from pydantic import BaseModel

from .agent import chat
from .logger import log_query

load_dotenv()
SHOW_SOURCES = os.getenv("SHOW_SOURCES", "false").lower() == "true"

app = FastAPI(title="DANA")


@app.get("/health")
def health():
    return {"status": "ok"}


class Message(BaseModel):
    role: str
    content: str


class Source(BaseModel):
    id: str
    title: str


class ChatRequest(BaseModel):
    question: str
    history: list[Message] = []


class ChatResponse(BaseModel):
    answer: str
    history: list[Message]
    sources: list[Source] | None = None


@app.post("/chat", response_model=ChatResponse)
def chat_endpoint(req: ChatRequest):
    history = [m.model_dump() for m in req.history]
    answer, sources = chat(req.question, history)
    log_query(req.question, answer, sources)
    return {
        "answer": answer,
        "history": history,
        "sources": sources if SHOW_SOURCES else None,
    }