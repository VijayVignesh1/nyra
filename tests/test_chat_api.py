from contextlib import asynccontextmanager

import pytest
from fastapi.testclient import TestClient

from personal_assistant.chat_api import app


class MockDatabase:
    def get_episode(self, episode_id):
        return {"exists": True}

    def close_episode(self, episode_id):
        return True
    
class MockApplication:
    def __init__(self):
        self.db = MockDatabase()

    async def generate_response(self, content, episode_id=None):
        yield "Hello "
        yield "from "
        yield "AI! "
        yield episode_id

    def start_new_episode(self, episode_id):
        return episode_id


@pytest.fixture
def client():

    mock_application = MockApplication()

    @asynccontextmanager
    async def test_lifespan(app):
        app.state.application = mock_application
        yield

    app.router.lifespan_context = test_lifespan

    with TestClient(app) as client:
        yield client

app.state.application = MockApplication()


def test_chat_api_endpoint_success(client):
    episode_id = "test-episode"

    response = client.post(
        "/api/chat",
        json={
            "content": "Hello",
            "episode_id": episode_id
        }
    )

    assert response.status_code == 200
    assert response.text == "Hello from AI! " + episode_id
    assert response.headers["content-type"].startswith("text/plain")


def test_chat_api_endpoint_streaming(client):

    episode_id = "test-episode"
    with client.stream(
        "POST",
        "/api/chat",
        json={
            "content": "Hello",
            "episode_id": episode_id
        }
    ) as response:

        assert response.status_code == 200

        chunks = list(response.iter_text())

        assert "".join(chunks) == "Hello from AI! " + episode_id


def test_chat_api_start_episode(client):

    episode_id = "test-episode"
    response = client.post(
        "/api/start_new_episode",
        json={
            "episode_id": episode_id
        }
    )

    assert response.status_code == 200
    assert response.json() == {"exists": True}


def test_chat_api_close_episode(client):

    episode_id = "test-episode"
    response = client.post(
        "/api/close_episode",
        json={
            "episode_id": episode_id
        }
    )

    assert response.status_code == 200
    assert response.json() == {"success": True}


def test_chat_api_is_episode(client):

    episode_id = "test-episode"
    response = client.post(
        "/api/is_episode",
        json={
            "episode_id": episode_id
        }
    )

    assert response.status_code == 200
    assert response.json() == {"exists": True}