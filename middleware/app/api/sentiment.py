from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.sentiment import SentimentCreate, SentimentResponse, SentimentDetail
from app.services import sentiment_service
from app.services.mirofish_client import MiroFishClient

router = APIRouter(prefix="/sentiment", tags=["sentiment"])


async def get_mirofish_client():
    from app.main import mirofish_client
    return mirofish_client


@router.post("", response_model=SentimentResponse)
async def create_sentiment_analysis(
    data: SentimentCreate,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
    client: MiroFishClient = Depends(get_mirofish_client),
):
    analysis = await sentiment_service.create_sentiment_analysis(
        db, data.model_dump(exclude={"max_rounds"})
    )
    background_tasks.add_task(_run_bg, analysis.id, data.max_rounds)
    return _to_response(analysis)


@router.get("", response_model=list[SentimentResponse])
async def list_analyses(db: AsyncSession = Depends(get_db)):
    analyses = await sentiment_service.list_sentiment_analyses(db)
    return [_to_response(a) for a in analyses]


@router.get("/{analysis_id}", response_model=SentimentDetail)
async def get_analysis(analysis_id: str, db: AsyncSession = Depends(get_db)):
    analysis = await sentiment_service.get_sentiment_analysis(db, analysis_id)
    if not analysis:
        raise HTTPException(status_code=404, detail="Sentiment analysis not found")
    return _to_detail(analysis)


@router.get("/{analysis_id}/status")
async def get_status(analysis_id: str, db: AsyncSession = Depends(get_db)):
    analysis = await sentiment_service.get_sentiment_analysis(db, analysis_id)
    if not analysis:
        raise HTTPException(status_code=404, detail="Sentiment analysis not found")
    return {"id": analysis.id, "status": analysis.status, "progress": analysis.progress, "error_message": analysis.error_message}


@router.get("/{analysis_id}/results")
async def get_results(analysis_id: str, db: AsyncSession = Depends(get_db)):
    analysis = await sentiment_service.get_sentiment_analysis(db, analysis_id)
    if not analysis:
        raise HTTPException(status_code=404, detail="Sentiment analysis not found")
    if analysis.status != "completed":
        raise HTTPException(status_code=400, detail=f"Not completed (status: {analysis.status})")
    return analysis.results or {}


async def _run_bg(analysis_id: str, max_rounds: int):
    from app.database import async_session
    from app.main import mirofish_client
    async with async_session() as db:
        analysis = await sentiment_service.get_sentiment_analysis(db, analysis_id)
        if analysis:
            await sentiment_service.run_sentiment_simulation(db, mirofish_client, analysis, max_rounds)


def _to_response(a) -> dict:
    return {
        "id": a.id, "name": a.name, "brand_name": a.brand_name,
        "status": a.status, "progress": a.progress,
        "error_message": a.error_message, "created_at": str(a.created_at),
    }

def _to_detail(a) -> dict:
    return {
        **_to_response(a),
        "product_description": a.product_description,
        "recent_news": a.recent_news or [],
        "target_demographics": a.target_demographics,
        "industry": a.industry,
        "results": a.results,
    }
