"""Serve the chat page and connect browser requests to the agent."""

import os
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env")

from agent.memory import open_conversation
from agent.controller import mode
from agent.workflow import reply

app = FastAPI(title="Gabay Aral — SDG 4 Learning Companion")
app.mount("/web", StaticFiles(directory=ROOT / "web"), name="web")
app.mount("/sources", StaticFiles(directory=ROOT / "knowledge" / "pdfs"), name="sources")
COOKIE = "ds314_session"


class ChatInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    message: str = Field(min_length=1, max_length=1500)


def browser_chat(request, response, *, reset=False):
    current = request.cookies.get(COOKIE)
    token, conversation = open_conversation(current, reset=reset)
    if token != current:
        response.set_cookie(
            COOKIE, token, httponly=True, samesite="strict",
            secure=request.url.scheme == "https" or os.getenv("RENDER") == "true",
        )
    response.headers["Cache-Control"] = "no-store"
    return conversation


@app.get("/")
def home():
    return FileResponse(ROOT / "web" / "index.html")


@app.get("/api/session")
def session(request: Request, response: Response):
    conversation = browser_chat(request, response)
    with conversation.lock:
        return {"configured": mode() == "gemini", "mode": mode(), "messages": list(conversation.messages)}


@app.post("/api/reset")
def reset(request: Request, response: Response):
    browser_chat(request, response, reset=True)
    return {"messages": []}


@app.post("/api/chat")
def chat(body: ChatInput, request: Request, response: Response):
    # Tools are read-only and validated; input length and concurrent requests are bounded.
    conversation = browser_chat(request, response)
    if not conversation.lock.acquire(blocking=False):
        raise HTTPException(409, "Please wait for your previous message to finish.")
    try:
        result = reply(body.message, list(conversation.messages))
        conversation.remember(body.message, result["answer"], result["trace"], result["sources"])
        return result
    finally:
        conversation.lock.release()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8000)
