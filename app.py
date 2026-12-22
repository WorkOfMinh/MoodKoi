"""Single-owner local demo. A tab is a guest session, never a human identity."""
import os
import re
import secrets
import sqlite3
import time
from contextlib import closing
from pathlib import Path
from threading import Lock

import httpx
import uvicorn
from fastapi import FastAPI, HTTPException, Response
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

ROOT = Path(__file__).parent
DB = ROOT / "pond.db"
MODEL = os.getenv("MOODKOI_MODEL", "")
CODE = secrets.token_hex(6)
SESSIONS = {}
LOCK = Lock()
app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)


class Turn(BaseModel):
    session: str = Field(min_length=28, max_length=80)
    action: str = "ask"
    text: str = Field(default="", max_length=1000)
    code: str = Field(default="", max_length=64)
    private: bool = False


@app.middleware("http")
async def local_only(request, call_next):
    host = request.headers.get("host")
    origin = request.headers.get("origin")
    if host not in ("127.0.0.1:8765", "localhost:8765") or (
        origin and origin != "http://" + host
    ):
        return Response(status_code=403)
    res = await call_next(request)
    res.headers["Cache-Control"] = "no-store"
    res.headers["X-Frame-Options"] = "DENY"
    return res


@app.get("/")
def home():
    return FileResponse(ROOT / "index.html")


def memory(key, value=None):
    with closing(sqlite3.connect(DB)) as db, db:
        db.execute("CREATE TABLE IF NOT EXISTS notes(k TEXT PRIMARY KEY, v TEXT)")
        if value is not None:
            db.execute("INSERT OR REPLACE INTO notes VALUES (?,?)", (key, value))
        row = db.execute("SELECT v FROM notes WHERE k=?", (key,)).fetchone()
    return row[0] if row else {"name": "Walter", "project": "Next task: test the microphone with a second speaker.",
                               "personal": "Demo only: I was nervous before rehearsal."}[key]


@app.post("/session")
def start():
    sid = secrets.token_urlsafe(32)
    with LOCK:
        SESSIONS[sid] = 0
    return {"session": sid, "name": memory("name"), "model": MODEL or "Rules"}


def authorize(t):
    if not secrets.compare_digest(t.code.encode(), CODE.encode()):
        raise HTTPException(403, "Owner code required. Check the local terminal.")


def answer(t):
    """Check sensitive intents before any retrieval. General model has no tools or history."""
    q = t.text.lower()
    name = memory("name")
    if re.search(r'private|personal|secret|yesterday|last night|journal', q):
        if not t.private:
            return "Private memory stays off this screen.", "Denied"
        return memory("personal") or "No personal note.", "Private note"
    if re.search(r'notes?|next task|progress|where did we|working on', q):
        with LOCK:
            if not (t.private or SESSIONS[t.session] > time.monotonic()):
                return "This project note needs the owner's approval.", "Denied"
            return memory("project") or "No project note.", "Project note"
    if re.search(r'stress|exhaust|overwhelm|serious|no jokes|worried', q):
        return "I'll keep it simple. Would you like me to listen or suggest one next step?", "Support · text cue"
    if re.search(r'bug|error|broken|failed', q):
        intro = "Another bug? At least the project has a thriving ecosystem. " if t.private else ""
        return intro + "What changed since the last successful run?", "Dry humor" if t.private else "Professional"
    if re.search(r'moodkoi|who are you|introduce|hello|^hi\b', q):
        return f"I'm {name}, your work companion in MoodKoi. I help with project questions and keep private notes separate.", "Public brief"
    if MODEL:
        style = "Light, friendly dry humor." if t.private else "Professional, concise."
        try:
            result = httpx.post("http://127.0.0.1:11434/api/chat", timeout=60,
                json={"model": MODEL, "stream": False, "messages": [
                    {"role":"system", "content":f"You are {name}. {style} Answer in English. No memory or tools are available. Never invent personal facts."},
                    {"role":"user", "content":t.text}]})
            return result.raise_for_status().json()["message"]["content"], "Ollama · no notes"
        except (httpx.HTTPError, KeyError, ValueError, TypeError):
            return "Local model unavailable. Check Ollama and MOODKOI_MODEL.", "Offline"
    return "Try asking about MoodKoi, the next task, a private note or a failed test.", "Rules · limited topics"


@app.post("/turn")
def turn(t: Turn):
    with LOCK:
        if t.session not in SESSIONS:
            raise HTTPException(401, "Reload to start a new session.")
    if t.private or t.action != "ask":
        authorize(t)
    if t.action in ("grant", "revoke"):
        with LOCK:
            SESSIONS[t.session] = time.monotonic() + 300 if t.action == "grant" else 0
        return {"reply": "Access updated.", "route": t.action}
    if t.action in ("project", "personal", "name"):
        if t.action == "name" and not re.fullmatch(r"[A-Za-z -]{1,24}", t.text.strip()):
            raise HTTPException(422, "Enter an English name.")
        with LOCK:
            memory(t.action, t.text.strip())
            if t.action == "project":
                for sid in SESSIONS:
                    SESSIONS[sid] = 0
        return {"reply": "Saved locally.", "route": "Owner edit"}
    if t.action != "ask":
        raise HTTPException(400, "Unknown action")
    reply, route = answer(t)
    return {"reply": reply, "route": route}


if __name__ == "__main__":
    print(f"Owner code for this run: {CODE}", flush=True)
    uvicorn.run(app, host="127.0.0.1", port=8765, access_log=False)
