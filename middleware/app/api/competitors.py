from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.competitor import CompetitorAnalysisCreate, CompetitorAnalysisResponse, CompetitorAnalysisDetail
from app.services import competitor_service
from app.services.mirofish_client import MiroFishClient

router = APIRouter(prefix="/competitors", tags=["competitors"])


async def get_mirofish_client():
    from app.main import mirofish_client
    return mirofish_client


@router.post("", response_model=CompetitorAnalysisResponse)
async def create_analysis(
    data: CompetitorAnalysisCreate,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
    client: MiroFishClient = Depends(get_mirofish_client),
):
    analysis = await competitor_service.create_competitor_analysis(
        db, {
            "name": data.name,
            "your_brand": data.your_brand,
            "your_position": data.your_position,
            "competitors": [c.model_dump() for c in data.competitors],
            "market_context": data.market_context,
            "audience_type": data.audience_type,
        }
    )
    background_tasks.add_task(_run_bg, analysis.id, data.max_rounds)
    return _to_response(analysis)


@router.get("", response_model=list[CompetitorAnalysisResponse])
async def list_analyses(db: AsyncSession = Depends(get_db)):
    analyses = await competitor_service.list_competitor_analyses(db)
    return [_to_response(a) for a in analyses]


@router.get("/{analysis_id}", response_model=CompetitorAnalysisDetail)
async def get_analysis(analysis_id: str, db: AsyncSession = Depends(get_db)):
    analysis = await competitor_service.get_competitor_analysis(db, analysis_id)
    if not analysis:
        raise HTTPException(status_code=404, detail="Competitor analysis not found")
    return _to_detail(analysis)


@router.get("/{analysis_id}/status")
async def get_status(analysis_id: str, db: AsyncSession = Depends(get_db)):
    analysis = await competitor_service.get_competitor_analysis(db, analysis_id)
    if not analysis:
        raise HTTPException(status_code=404, detail="Competitor analysis not found")
    return {"id": analysis.id, "status": analysis.status, "progress": analysis.progress, "error_message": analysis.error_message}


@router.get("/{analysis_id}/results")
async def get_results(analysis_id: str, db: AsyncSession = Depends(get_db)):
    analysis = await competitor_service.get_competitor_analysis(db, analysis_id)
    if not analysis:
        raise HTTPException(status_code=404, detail="Competitor analysis not found")
    if analysis.status != "completed":
        raise HTTPException(status_code=400, detail=f"Not completed (status: {analysis.status})")
    return analysis.results or {}


async def _run_bg(analysis_id: str, max_rounds: int):
    from app.database import async_session
    from app.main import mirofish_client
    async with async_session() as db:
        analysis = await competitor_service.get_competitor_analysis(db, analysis_id)
        if analysis:
            await competitor_service.run_competitor_simulation(db, mirofish_client, analysis, max_rounds)


def _to_response(a) -> dict:
    return {
        "id": a.id, "name": a.name, "your_brand": a.your_brand,
        "status": a.status, "progress": a.progress,
        "error_message": a.error_message, "created_at": str(a.created_at),
    }

def _to_detail(a) -> dict:
    return {
        **_to_response(a),
        "your_position": a.your_position,
        "competitors": a.competitors or [],
        "market_context": a.market_context,
        "results": a.results,
    }
