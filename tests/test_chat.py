import pytest
from fastapi.testclient import TestClient

from personal_assistant.chat_api import app, application

client = TestClient(app)


@pytest.fixture
def mock_generate_response(monkeypatch):

    async def fake_generate_response(content, episode_id=None):
        yield "Hello "
        yield "from "
        yield "AI! "
        yield episode_id

    monkeypatch.setattr(
        application,
        "generate_response",
        fake_generate_response
    )

@pytest.fixture
def mock_start_new_episode(monkeypatch):

    async def fake_start_new_episode(episode_id):
        return episode_id

    monkeypatch.setattr(
        application,
        "start_new_episode",
        fake_start_new_episode
    )

@pytest.fixture
def mock_close_episode(monkeypatch):

    async def fake_close_episode(episode_id):
        return episode_id

    monkeypatch.setattr(
        application.db,
        "close_episode",
        fake_close_episode
    )

@pytest.fixture
def mock_get_episode(monkeypatch):

    async def fake_get_episode(episode_id):
        return {"exists": True}

    monkeypatch.setattr(
        application.db,
        "get_episode",
        fake_get_episode
    )

def test_chat_api_endpoint_success(mock_generate_response):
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


def test_chat_api_endpoint_streaming(mock_generate_response):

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


def test_chat_api_start_episode(mock_start_new_episode):

    episode_id = "test-episode"
    response = client.post(
        "/api/start_new_episode",
        json={
            "episode_id": episode_id
        }
    )

    assert response.status_code == 200
    assert response.json() == {"exists": True}


def test_chat_api_close_episode(mock_close_episode):

    episode_id = "test-episode"
    response = client.post(
        "/api/close_episode",
        json={
            "episode_id": episode_id
        }
    )

    assert response.status_code == 200
    assert response.json() == {"success": True}


def test_chat_api_is_episode(mock_get_episode):

    episode_id = "test-episode"
    response = client.post(
        "/api/is_episode",
        json={
            "episode_id": episode_id
        }
    )

    assert response.status_code == 200
    assert response.json() == {"exists": True}