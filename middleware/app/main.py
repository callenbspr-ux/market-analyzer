from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import init_db
from app.api.router import api_router
from app.services.mirofish_client import MiroFishClient

mirofish_client: MiroFishClient


@asynccontextmanager
async def lifespan(app: FastAPI):
    global mirofish_client
    mirofish_client = MiroFishClient(settings.mirofish_api_url)
    await init_db()
    yield
    await mirofish_client.close()


app = FastAPI(
    title="Market Analyzer",
    description="Marketing intelligence platform powered by MiroFish multi-agent simulation",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router)
