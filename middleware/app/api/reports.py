from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.report import ReportResponse, ReportDetail, ReportChatRequest, ReportChatResponse
from app.services import report_service
from app.services.mirofish_client import MiroFishClient

router = APIRouter(prefix="/reports", tags=["reports"])


async def get_mirofish_client():
    from app.main import mirofish_client
    return mirofish_client


@router.get("", response_model=list[ReportResponse])
async def list_reports(db: AsyncSession = Depends(get_db)):
    reports = await report_service.list_reports(db)
    return [_to_response(r) for r in reports]


@router.get("/{report_id}", response_model=ReportDetail)
async def get_report(report_id: str, db: AsyncSession = Depends(get_db)):
    report = await report_service.get_report(db, report_id)
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    return _to_detail(report)


@router.get("/by-source/{source_id}", response_model=list[ReportResponse])
async def get_reports_by_source(source_id: str, db: AsyncSession = Depends(get_db)):
    reports = await report_service.get_reports_by_source(db, source_id)
    return [_to_response(r) for r in reports]


@router.post("/{report_id}/chat", response_model=ReportChatResponse)
async def chat_with_report(
    report_id: str,
    data: ReportChatRequest,
    db: AsyncSession = Depends(get_db),
    client: MiroFishClient = Depends(get_mirofish_client),
):
    report = await report_service.get_report(db, report_id)
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")

    response_text = await report_service.chat_with_report(db, client, report, data.message)
    return {"response": response_text, "simulation_id": report.mirofish_simulation_id or ""}


def _to_response(r) -> dict:
    return {
        "id": r.id, "simulation_type": r.simulation_type,
        "source_id": r.source_id, "title": r.title,
        "status": r.status, "created_at": str(r.created_at),
    }

def _to_detail(r) -> dict:
    return {
        **_to_response(r),
        "content_markdown": r.content_markdown,
        "sections": r.sections,
        "mirofish_report_id": r.mirofish_report_id,
    }
