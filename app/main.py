from __future__ import annotations

from typing import Literal

from fastapi import FastAPI
from pydantic import BaseModel, Field

from app.agent import run_agent
from app.tools import TOOL_SCHEMAS

app = FastAPI(title="Operator", version="0.1.0")


class Message(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class ChatRequest(BaseModel):
    messages: list[Message] = Field(default_factory=list)


@app.get("/health")
def health() -> dict:
    return {"ok": True, "service": "operator"}


@app.get("/tools")
def tools() -> dict:
    return {"tools": TOOL_SCHEMAS}


@app.post("/chat")
async def chat_endpoint(req: ChatRequest) -> dict:
    messages = [m.model_dump() for m in req.messages][-8:]
    return await run_agent(messages)
