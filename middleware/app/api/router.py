from fastapi import APIRouter

from app.api.health import router as health_router
from app.api.campaigns import router as campaigns_router
from app.api.sentiment import router as sentiment_router
from app.api.competitors import router as competitors_router
from app.api.reports import router as reports_router

api_router = APIRouter(prefix="/api")
api_router.include_router(health_router)
api_router.include_router(campaigns_router)
api_router.include_router(sentiment_router)
api_router.include_router(competitors_router)
api_router.include_router(reports_router)
