from collections.abc import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from personal_assistant.application.app import Application

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

application = Application(
    llm_model_name="gemma4:e2b",
    embedding_model_name="Qwen/Qwen3-Embedding-0.6B",
)

class ChatRequest(BaseModel):
    content: str
    episode_id: str

class EpisodeRequest(BaseModel):
    episode_id: str

@app.post("/api/is_episode")
async def is_episode(request: EpisodeRequest) -> dict[str, bool]:
    episode = application.db.get_episode(request.episode_id)
    if not episode:
        return {"exists": False}
    return {"exists": True}

@app.post("/api/start_new_episode")
async def start_new_episode(request: EpisodeRequest) -> dict[str, bool]:
    episode = application.start_new_episode(request.episode_id)
    if episode:
        return {"exists": True}
    return {"exists": False}

@app.post("/api/close_episode")
async def close_episode(request: EpisodeRequest) -> dict[str, bool]:
    try:
        application.db.close_episode(request.episode_id)
        return {"success": True}
    except ValueError:
        return {"success": False}

@app.post("/api/chat")
async def chat(message: ChatRequest) -> StreamingResponse:

    async def generate() -> AsyncGenerator[str, None]:
        async for chunk in application.generate_response(message.content, episode_id=message.episode_id):
            yield chunk

    return StreamingResponse(
        generate(),
        media_type="text/plain"
    )