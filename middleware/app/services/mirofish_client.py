from __future__ import annotations

import asyncio
import io
from typing import Any

import httpx


class MiroFishClient:
    """Async HTTP client wrapping all MiroFish API endpoints."""

    def __init__(self, base_url: str):
        self.base_url = base_url.rstrip("/")
        self.client = httpx.AsyncClient(base_url=self.base_url, timeout=300.0)

    async def close(self):
        await self.client.aclose()

    # -------------------------------------------------------------------------
    # Health
    # -------------------------------------------------------------------------
    async def health_check(self) -> bool:
        try:
            resp = await self.client.get("/", timeout=10.0)
            return resp.status_code == 200
        except httpx.HTTPError:
            return False

    # -------------------------------------------------------------------------
    # Graph Blueprint (/api/graph)
    # -------------------------------------------------------------------------
    async def create_ontology(
        self, file_content: bytes, filename: str, requirements: str
    ) -> dict:
        files = {"files": (filename, io.BytesIO(file_content), "text/markdown")}
        data = {"requirements": requirements}
        resp = await self.client.post("/api/graph/ontology/generate", files=files, data=data)
        resp.raise_for_status()
        return resp.json()

    async def build_graph(
        self,
        project_id: str,
        graph_name: str | None = None,
        chunk_size: int = 500,
        chunk_overlap: int = 50,
    ) -> str:
        payload: dict[str, Any] = {
            "project_id": project_id,
            "chunk_size": chunk_size,
            "chunk_overlap": chunk_overlap,
        }
        if graph_name:
            payload["graph_name"] = graph_name
        resp = await self.client.post("/api/graph/build", json=payload)
        resp.raise_for_status()
        return resp.json().get("task_id", "")

    async def poll_task(self, task_id: str, max_wait: float = 600.0) -> dict:
        return await self._poll(f"/api/graph/task/{task_id}", max_wait=max_wait)

    async def get_project(self, project_id: str) -> dict:
        resp = await self.client.get(f"/api/graph/project/{project_id}")
        resp.raise_for_status()
        return resp.json()

    async def list_projects(self) -> list[dict]:
        resp = await self.client.get("/api/graph/project/list")
        resp.raise_for_status()
        return resp.json()

    async def get_graph_data(self, graph_id: str) -> dict:
        resp = await self.client.get(f"/api/graph/data/{graph_id}")
        resp.raise_for_status()
        return resp.json()

    async def delete_project(self, project_id: str) -> dict:
        resp = await self.client.delete(f"/api/graph/project/{project_id}")
        resp.raise_for_status()
        return resp.json()

    # -------------------------------------------------------------------------
    # Simulation Blueprint (/api/simulation)
    # -------------------------------------------------------------------------
    async def create_simulation(self, project_id: str, **kwargs) -> dict:
        payload = {"project_id": project_id, **kwargs}
        resp = await self.client.post("/api/simulation/create", json=payload)
        resp.raise_for_status()
        return resp.json()

    async def prepare_simulation(self, simulation_id: str) -> str:
        resp = await self.client.post(
            "/api/simulation/prepare", json={"simulation_id": simulation_id}
        )
        resp.raise_for_status()
        return resp.json().get("task_id", "")

    async def poll_preparation(self, task_id: str, max_wait: float = 600.0) -> dict:
        return await self._poll(
            "/api/simulation/prepare/status",
            method="post",
            json={"task_id": task_id},
            max_wait=max_wait,
        )

    async def start_simulation(
        self,
        simulation_id: str,
        platforms: list[str] | None = None,
        max_rounds: int = 10,
    ) -> dict:
        payload: dict[str, Any] = {
            "simulation_id": simulation_id,
            "max_rounds": max_rounds,
        }
        if platforms:
            payload["platforms"] = platforms
        resp = await self.client.post("/api/simulation/start", json=payload)
        resp.raise_for_status()
        return resp.json()

    async def stop_simulation(self, simulation_id: str) -> dict:
        resp = await self.client.post(
            "/api/simulation/stop", json={"simulation_id": simulation_id}
        )
        resp.raise_for_status()
        return resp.json()

    async def get_simulation(self, simulation_id: str) -> dict:
        resp = await self.client.get(f"/api/simulation/{simulation_id}")
        resp.raise_for_status()
        return resp.json()

    async def get_run_status(self, simulation_id: str) -> dict:
        resp = await self.client.get(f"/api/simulation/{simulation_id}/run-status")
        resp.raise_for_status()
        return resp.json()

    async def get_run_detail(self, simulation_id: str) -> dict:
        resp = await self.client.get(f"/api/simulation/{simulation_id}/run-status/detail")
        resp.raise_for_status()
        return resp.json()

    async def get_profiles(self, simulation_id: str) -> dict:
        resp = await self.client.get(f"/api/simulation/{simulation_id}/profiles")
        resp.raise_for_status()
        return resp.json()

    async def get_posts(self, simulation_id: str) -> list:
        resp = await self.client.get(f"/api/simulation/{simulation_id}/posts")
        resp.raise_for_status()
        return resp.json()

    async def get_actions(self, simulation_id: str) -> list:
        resp = await self.client.get(f"/api/simulation/{simulation_id}/actions")
        resp.raise_for_status()
        return resp.json()

    async def get_agent_stats(self, simulation_id: str) -> dict:
        resp = await self.client.get(f"/api/simulation/{simulation_id}/agent-stats")
        resp.raise_for_status()
        return resp.json()

    async def get_timeline(self, simulation_id: str) -> list:
        resp = await self.client.get(f"/api/simulation/{simulation_id}/timeline")
        resp.raise_for_status()
        return resp.json()

    async def get_config(self, simulation_id: str) -> dict:
        resp = await self.client.get(f"/api/simulation/{simulation_id}/config")
        resp.raise_for_status()
        return resp.json()

    async def interview_agent(
        self, simulation_id: str, agent_id: str, question: str
    ) -> dict:
        resp = await self.client.post(
            "/api/simulation/interview",
            json={
                "simulation_id": simulation_id,
                "agent_id": agent_id,
                "question": question,
            },
        )
        resp.raise_for_status()
        return resp.json()

    async def interview_batch(
        self, simulation_id: str, agent_ids: list[str], question: str
    ) -> list:
        resp = await self.client.post(
            "/api/simulation/interview/batch",
            json={
                "simulation_id": simulation_id,
                "agent_ids": agent_ids,
                "question": question,
            },
        )
        resp.raise_for_status()
        return resp.json()

    async def interview_all(self, simulation_id: str, question: str) -> list:
        resp = await self.client.post(
            "/api/simulation/interview/all",
            json={"simulation_id": simulation_id, "question": question},
        )
        resp.raise_for_status()
        return resp.json()

    async def list_simulations(self) -> list[dict]:
        resp = await self.client.get("/api/simulation/list")
        resp.raise_for_status()
        return resp.json()

    async def get_simulation_history(self) -> list[dict]:
        resp = await self.client.get("/api/simulation/history")
        resp.raise_for_status()
        return resp.json()

    # -------------------------------------------------------------------------
    # Report Blueprint (/api/report)
    # -------------------------------------------------------------------------
    async def generate_report(self, simulation_id: str) -> dict:
        resp = await self.client.post(
            "/api/report/generate", json={"simulation_id": simulation_id}
        )
        resp.raise_for_status()
        return resp.json()

    async def poll_report(self, task_id: str, max_wait: float = 600.0) -> dict:
        return await self._poll(
            "/api/report/generate/status",
            method="post",
            json={"task_id": task_id},
            max_wait=max_wait,
        )

    async def get_report(self, report_id: str) -> dict:
        resp = await self.client.get(f"/api/report/{report_id}")
        resp.raise_for_status()
        return resp.json()

    async def get_report_by_simulation(self, simulation_id: str) -> dict:
        resp = await self.client.get(f"/api/report/by-simulation/{simulation_id}")
        resp.raise_for_status()
        return resp.json()

    async def get_report_sections(self, report_id: str) -> list:
        resp = await self.client.get(f"/api/report/{report_id}/sections")
        resp.raise_for_status()
        return resp.json()

    async def chat_with_report(
        self, simulation_id: str, message: str, history: list[dict] | None = None
    ) -> dict:
        payload: dict[str, Any] = {
            "simulation_id": simulation_id,
            "message": message,
        }
        if history:
            payload["history"] = history
        resp = await self.client.post("/api/report/chat", json=payload)
        resp.raise_for_status()
        return resp.json()

    async def list_reports(self) -> list[dict]:
        resp = await self.client.get("/api/report/list")
        resp.raise_for_status()
        return resp.json()

    # -------------------------------------------------------------------------
    # Polling helper with exponential backoff
    # -------------------------------------------------------------------------
    async def poll_simulation_until_done(
        self, simulation_id: str, max_wait: float = 600.0
    ) -> dict:
        elapsed = 0.0
        interval = 2.0
        while elapsed < max_wait:
            status = await self.get_run_status(simulation_id)
            state = status.get("status", "")
            if state in ("completed", "done", "finished", "failed", "error"):
                return status
            await asyncio.sleep(interval)
            elapsed += interval
            interval = min(interval * 1.3, 10.0)
        raise TimeoutError(f"Simulation {simulation_id} did not complete within {max_wait}s")

    async def _poll(
        self,
        url: str,
        method: str = "get",
        json: dict | None = None,
        max_wait: float = 600.0,
    ) -> dict:
        elapsed = 0.0
        interval = 2.0
        while elapsed < max_wait:
            if method == "post":
                resp = await self.client.post(url, json=json)
            else:
                resp = await self.client.get(url)
            resp.raise_for_status()
            data = resp.json()
            status = data.get("status", "")
            progress = data.get("progress", 0)
            if status in ("completed", "done", "finished", "success") or progress >= 100:
                return data
            if status in ("failed", "error"):
                return data
            await asyncio.sleep(interval)
            elapsed += interval
            interval = min(interval * 1.3, 10.0)
        raise TimeoutError(f"Poll for {url} did not complete within {max_wait}s")
