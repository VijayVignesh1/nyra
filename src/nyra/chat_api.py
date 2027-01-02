from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from typing import Any

from fastapi import Depends, FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from nyra.application.app import Application
from nyra.system.detector import detect_system_profile
from nyra.system.schema import OperatingSystem


def get_application(request: Request) -> Any:
    return request.app.state.application

@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:

    print("Initializing Nyra...")
    os = detect_system_profile().os
    print(f"Detected OS: {os} ")
    if os != OperatingSystem.DARWIN:
        application = Application(
            llm_model_name="gemma4:e2b",
            embedding_model_name="Qwen/Qwen3-Embedding-0.6B",
        )
    else:
        print("macOS detected, using litert-community/gemma-4-E2B-it-litert-lm/gemma-4-E2B-it.litertlm model for Nyra")
        application = Application(
            llm_model_name="litert-community/gemma-4-E2B-it-litert-lm/gemma-4-E2B-it.litertlm",
            embedding_model_name="Qwen/Qwen3-Embedding-0.6B",
        )

    app.state.application = application

    yield

app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    content: str
    episode_id: str

class EpisodeRequest(BaseModel):
    episode_id: str
    custom: dict[str, Any] | None = None

class EpisodeResponse(BaseModel):
    episode_id: str
    exists: bool

@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ready"}

@app.post("/api/is_episode")
async def is_episode(request: EpisodeRequest, application: Application = Depends(get_application),) -> EpisodeResponse:  # noqa: B008
    episode = application.db.get_episode(request.episode_id)
    if not episode:
        return EpisodeResponse(episode_id=request.episode_id, exists=False)
    return EpisodeResponse(episode_id=request.episode_id, exists=True)

@app.post("/api/start_new_episode")
async def start_new_episode(request: EpisodeRequest, application: Application = Depends(get_application),) -> EpisodeResponse:  # noqa: B008
    _ = application.start_new_episode(request.episode_id)
    return EpisodeResponse(episode_id=request.episode_id, exists=True)

@app.post("/api/close_episode")
async def close_episode(request: EpisodeRequest, application: Application = Depends(get_application),) -> EpisodeResponse:  # noqa: B008
    try:
        application.db.close_episode(request.episode_id)
        return EpisodeResponse(episode_id=request.episode_id, exists=False)
    except ValueError:
        return EpisodeResponse(episode_id=request.episode_id, exists=False)

@app.post("/api/chat")
async def chat(message: ChatRequest, application: Application = Depends(get_application),) -> StreamingResponse:  # noqa: B008

    async def generate() -> AsyncGenerator[str, None]:
        async for chunk in application.generate_response(message.content, episode_id=message.episode_id):
            yield chunk

    return StreamingResponse(
        generate(),
        media_type="text/plain"
    )

@app.get("/api/episodes")
async def list_episodes(application: Application = Depends(get_application),) -> list[dict[str, str]]:  # noqa: B008
    episodes = application.db.get_all_episodes()
    episode_ids = [{"episode_id": episode.episode_id, "title": episode.started_at} for episode in episodes]
    return episode_ids


@app.post("/api/episodes/{episode_id}")
async def get_episode(episode_id: str, application: Application = Depends(get_application),) -> dict[str, str | bool | None]:  # noqa: B008
    episode = application.db.get_episode(episode_id)
    if not episode:
        return {"episode_id": episode_id, "exists": None}
    return {"episode_id": episode.episode_id, "exists": True}

@app.get("/api/episodes/{episode_id}/messages")
async def get_episode_messages(episode_id: str, application: Application = Depends(get_application),) -> list[dict[str, str]]:  # noqa: B008
    messages = application.db.get_messages_by_episode(episode_id)
    return [{"message_id": message.message_id, "episode_id": message.episode_id, "timestamp": message.timestamp, "role": message.role, "content": message.content} for message in messages]