"""FastAPI server for the AI Assistant."""

import logging
import time
from contextlib import asynccontextmanager
from typing import Any, Dict, List, Optional

from fastapi import FastAPI, HTTPException, Header, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from config import API_KEY
from core.assistant import AIAssistant

logger = logging.getLogger("api")

# Rate limiter
_rate_limit_store: Dict[str, List[float]] = {}
RATE_LIMIT = 30
RATE_WINDOW = 60


def check_rate_limit(client_id: str) -> bool:
    now = time.time()
    if client_id not in _rate_limit_store:
        _rate_limit_store[client_id] = []
    _rate_limit_store[client_id] = [
        t for t in _rate_limit_store[client_id] if now - t < RATE_WINDOW
    ]
    if len(_rate_limit_store[client_id]) >= RATE_LIMIT:
        return False
    _rate_limit_store[client_id].append(now)
    return True


# Pydantic models
class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=4000)
    use_memory: bool = True


class ChatResponse(BaseModel):
    reply: str
    recalled_memories: int


class MemoryRequest(BaseModel):
    fact: str = Field(..., min_length=1, max_length=2000)


class RecallRequest(BaseModel):
    query: str = Field(..., min_length=1)
    n: int = Field(default=5, ge=1, le=20)


class StatusResponse(BaseModel):
    name: str
    llm_provider: str
    short_term_messages: int
    long_term_memories: int


# Lifespan management
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("API server starting...")
    app.state.assistant = AIAssistant()
    yield
    logger.info("API server shutting down...")
    app.state.assistant.close()


app = FastAPI(
    title="AI Assistant API",
    description="Chat API with memory and personality",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def verify_api_key(x_api_key: Optional[str] = Header(None)) -> None:
    if x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid or missing API key")


@app.middleware("http")
async def rate_limit_middleware(request: Request, call_next):
    client_id = request.client.host if request.client else "unknown"
    if not check_rate_limit(client_id):
        return JSONResponse(
            status_code=429,
            content={"detail": "Rate limit exceeded. Try again later."}
        )
    return await call_next(request)


@app.get("/health")
async def health_check() -> Dict[str, str]:
    return {"status": "healthy", "service": "ai-assistant"}


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest, x_api_key: Optional[str] = Header(None)) -> Dict[str, Any]:
    verify_api_key(x_api_key)
    assistant: AIAssistant = request.app.state.assistant
    reply = assistant.ask(request.message, use_memory=request.use_memory)
    return {"reply": reply, "recalled_memories": len(assistant.recall(request.message, n=3))}


@app.post("/remember")
async def remember(request: MemoryRequest, x_api_key: Optional[str] = Header(None)) -> Dict[str, bool]:
    verify_api_key(x_api_key)
    assistant: AIAssistant = request.app.state.assistant
    success = assistant.remember(request.fact)
    return {"success": success}


@app.post("/recall")
async def recall(request: RecallRequest, x_api_key: Optional[str] = Header(None)) -> Dict[str, List[str]]:
    verify_api_key(x_api_key)
    assistant: AIAssistant = request.app.state.assistant
    memories = assistant.recall(request.query, n=request.n)
    return {"memories": memories}


@app.get("/status", response_model=StatusResponse)
async def status(x_api_key: Optional[str] = Header(None)) -> Dict[str, Any]:
    verify_api_key(x_api_key)
    assistant: AIAssistant = request.app.state.assistant
    return assistant.status()


@app.delete("/memory")
async def clear_memory(scope: str = "short", x_api_key: Optional[str] = Header(None)) -> Dict[str, str]:
    verify_api_key(x_api_key)
    if scope not in ("short", "long", "all"):
        raise HTTPException(status_code=400, detail="scope must be short, long, or all")
    assistant: AIAssistant = request.app.state.assistant
    assistant.clear_memory(scope)
    return {"message": f"{scope} memory cleared"}


def start_server(assistant: AIAssistant, host: str, port: int) -> None:
    import uvicorn
    uvicorn.run(app, host=host, port=port)
