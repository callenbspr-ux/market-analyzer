import asyncio

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.campaign import CampaignCreate, CampaignResponse, CampaignDetail
from app.services import campaign_service
from app.services.mirofish_client import MiroFishClient

router = APIRouter(prefix="/campaigns", tags=["campaigns"])


async def get_mirofish_client():
    from app.main import mirofish_client
    return mirofish_client


@router.post("", response_model=CampaignResponse)
async def create_campaign(
    data: CampaignCreate,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
    client: MiroFishClient = Depends(get_mirofish_client),
):
    campaign = await campaign_service.create_campaign(db, data.model_dump(exclude={"max_rounds"}))

    # Run simulation in background
    background_tasks.add_task(
        _run_simulation_bg, campaign.id, data.max_rounds
    )

    return _to_response(campaign)


@router.get("", response_model=list[CampaignResponse])
async def list_campaigns(db: AsyncSession = Depends(get_db)):
    campaigns = await campaign_service.list_campaigns(db)
    return [_to_response(c) for c in campaigns]


@router.get("/{campaign_id}", response_model=CampaignDetail)
async def get_campaign(campaign_id: str, db: AsyncSession = Depends(get_db)):
    campaign = await campaign_service.get_campaign(db, campaign_id)
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    return _to_detail(campaign)


@router.get("/{campaign_id}/status")
async def get_campaign_status(campaign_id: str, db: AsyncSession = Depends(get_db)):
    campaign = await campaign_service.get_campaign(db, campaign_id)
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    return {
        "id": campaign.id,
        "status": campaign.status,
        "progress": campaign.progress,
        "error_message": campaign.error_message,
    }


@router.get("/{campaign_id}/results")
async def get_campaign_results(campaign_id: str, db: AsyncSession = Depends(get_db)):
    campaign = await campaign_service.get_campaign(db, campaign_id)
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    if campaign.status != "completed":
        raise HTTPException(status_code=400, detail=f"Campaign not completed (status: {campaign.status})")
    return campaign.results or {}


async def _run_simulation_bg(campaign_id: str, max_rounds: int):
    from app.database import async_session
    from app.main import mirofish_client

    async with async_session() as db:
        campaign = await campaign_service.get_campaign(db, campaign_id)
        if campaign:
            await campaign_service.run_campaign_simulation(db, mirofish_client, campaign, max_rounds)


def _to_response(c) -> dict:
    return {
        "id": c.id,
        "name": c.name,
        "product_name": c.product_name,
        "company_name": c.company_name,
        "campaign_type": c.campaign_type,
        "status": c.status,
        "progress": c.progress,
        "error_message": c.error_message,
        "created_at": str(c.created_at),
        "updated_at": str(c.updated_at),
    }


def _to_detail(c) -> dict:
    return {
        **_to_response(c),
        "product_category": c.product_category,
        "campaign_description": c.campaign_description,
        "target_audience": c.target_audience,
        "key_messages": c.key_messages or [],
        "channels": c.channels or [],
        "budget_tier": c.budget_tier,
        "audience_type": c.audience_type,
        "market_context": c.market_context,
        "mirofish_project_id": c.mirofish_project_id,
        "mirofish_simulation_id": c.mirofish_simulation_id,
        "mirofish_report_id": c.mirofish_report_id,
        "results": c.results,
    }
