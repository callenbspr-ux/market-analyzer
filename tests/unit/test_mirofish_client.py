"""Unit tests for MiroFishClient (mocked HTTP)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent / "middleware"))

import pytest
import httpx
from unittest.mock import AsyncMock, patch, MagicMock

from app.services.mirofish_client import MiroFishClient


@pytest.fixture
def client():
    return MiroFishClient("http://fake:5001")


@pytest.mark.asyncio
async def test_health_check_success(client):
    with patch.object(client.client, "get", new_callable=AsyncMock) as mock_get:
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_get.return_value = mock_resp
        result = await client.health_check()
        assert result is True


@pytest.mark.asyncio
async def test_health_check_failure(client):
    with patch.object(client.client, "get", new_callable=AsyncMock) as mock_get:
        mock_get.side_effect = httpx.ConnectError("connection refused")
        result = await client.health_check()
        assert result is False


@pytest.mark.asyncio
async def test_list_projects(client):
    with patch.object(client.client, "get", new_callable=AsyncMock) as mock_get:
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.json.return_value = [{"id": "p1"}, {"id": "p2"}]
        mock_resp.raise_for_status = MagicMock()
        mock_get.return_value = mock_resp
        projects = await client.list_projects()
        assert len(projects) == 2
        assert projects[0]["id"] == "p1"


@pytest.mark.asyncio
async def test_create_simulation(client):
    with patch.object(client.client, "post", new_callable=AsyncMock) as mock_post:
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.json.return_value = {"simulation_id": "sim1"}
        mock_resp.raise_for_status = MagicMock()
        mock_post.return_value = mock_resp
        result = await client.create_simulation("project1")
        assert result["simulation_id"] == "sim1"


@pytest.mark.asyncio
async def test_get_posts(client):
    with patch.object(client.client, "get", new_callable=AsyncMock) as mock_get:
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.json.return_value = [{"content": "post1"}, {"content": "post2"}]
        mock_resp.raise_for_status = MagicMock()
        mock_get.return_value = mock_resp
        posts = await client.get_posts("sim1")
        assert len(posts) == 2


@pytest.mark.asyncio
async def test_interview_all(client):
    with patch.object(client.client, "post", new_callable=AsyncMock) as mock_post:
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.json.return_value = [{"agent_id": "a1", "response": "I love it"}]
        mock_resp.raise_for_status = MagicMock()
        mock_post.return_value = mock_resp
        results = await client.interview_all("sim1", "What do you think?")
        assert len(results) == 1
        assert "love" in results[0]["response"]
