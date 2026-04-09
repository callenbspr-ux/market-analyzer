"""Smoke test: runs a minimal campaign simulation end-to-end.

Requires the full Docker stack (MiroFish + middleware) to be running.
Timeout: 5 minutes.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent / "middleware"))

import pytest
import httpx

MIDDLEWARE_URL = "http://localhost:8000"


@pytest.mark.integration
@pytest.mark.asyncio
async def test_smoke_campaign_e2e():
    async with httpx.AsyncClient(base_url=MIDDLEWARE_URL, timeout=300.0) as client:
        # 1. Check health
        health = await client.get("/api/health")
        assert health.status_code == 200
        data = health.json()
        assert data["mirofish"] == "connected"

        # 2. Create a minimal campaign
        campaign_data = {
            "name": "Smoke Test Campaign",
            "product_name": "TestWidget",
            "company_name": "TestCorp",
            "product_category": "Technology",
            "campaign_type": "social_media",
            "campaign_description": "A simple test campaign for smoke testing.",
            "target_audience": "General consumers",
            "key_messages": ["Innovation matters"],
            "channels": ["Twitter"],
            "budget_tier": "low",
            "audience_type": "consumer",
            "max_rounds": 2,
        }
        resp = await client.post("/api/campaigns", json=campaign_data)
        assert resp.status_code == 200
        campaign = resp.json()
        campaign_id = campaign["id"]
        assert campaign["status"] == "created"

        # 3. Poll until complete (max 5 minutes)
        import asyncio
        for _ in range(150):  # 150 * 2s = 5min
            await asyncio.sleep(2)
            status_resp = await client.get(f"/api/campaigns/{campaign_id}/status")
            status = status_resp.json()
            if status["status"] in ("completed", "failed"):
                break

        assert status["status"] == "completed", f"Expected completed, got {status['status']}: {status.get('error_message')}"

        # 4. Verify results
        results_resp = await client.get(f"/api/campaigns/{campaign_id}/results")
        assert results_resp.status_code == 200
        results = results_resp.json()
        assert "metrics" in results
        assert results["metrics"]["total_posts"] >= 0
