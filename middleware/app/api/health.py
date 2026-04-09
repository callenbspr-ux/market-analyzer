from fastapi import APIRouter, Depends

from app.services.mirofish_client import MiroFishClient

router = APIRouter(tags=["health"])


async def get_mirofish_client():
    from app.main import mirofish_client

    return mirofish_client


@router.get("/health")
async def health_check(client: MiroFishClient = Depends(get_mirofish_client)):
    mirofish_healthy = await client.health_check()
    return {
        "status": "healthy" if mirofish_healthy else "degraded",
        "middleware": "ok",
        "mirofish": "connected" if mirofish_healthy else "unreachable",
    }
