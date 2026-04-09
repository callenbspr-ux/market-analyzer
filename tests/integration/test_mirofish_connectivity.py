"""Integration tests that require a running MiroFish instance."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent / "middleware"))

import pytest
from app.services.mirofish_client import MiroFishClient


@pytest.fixture
def client():
    return MiroFishClient("http://localhost:5001")


@pytest.mark.integration
@pytest.mark.asyncio
async def test_mirofish_health(client):
    healthy = await client.health_check()
    assert healthy, "MiroFish should be reachable at localhost:5001"


@pytest.mark.integration
@pytest.mark.asyncio
async def test_list_projects(client):
    projects = await client.list_projects()
    assert isinstance(projects, list)


@pytest.mark.integration
@pytest.mark.asyncio
async def test_list_simulations(client):
    simulations = await client.list_simulations()
    assert isinstance(simulations, list)
