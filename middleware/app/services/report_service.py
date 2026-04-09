"""Report generation and management service."""

from __future__ import annotations

import uuid
import logging
from datetime import datetime

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.report import Report
from app.services.mirofish_client import MiroFishClient

logger = logging.getLogger(__name__)


async def get_report(db: AsyncSession, report_id: str) -> Report | None:
    result = await db.execute(select(Report).where(Report.id == report_id))
    return result.scalar_one_or_none()


async def get_reports_by_source(db: AsyncSession, source_id: str) -> list[Report]:
    result = await db.execute(
        select(Report).where(Report.source_id == source_id).order_by(Report.created_at.desc())
    )
    return list(result.scalars().all())


async def list_reports(db: AsyncSession) -> list[Report]:
    result = await db.execute(select(Report).order_by(Report.created_at.desc()))
    return list(result.scalars().all())


async def create_and_fetch_report(
    db: AsyncSession,
    client: MiroFishClient,
    simulation_type: str,
    source_id: str,
    mirofish_simulation_id: str,
    mirofish_report_id: str | None = None,
) -> Report:
    report = Report(
        id=str(uuid.uuid4()),
        simulation_type=simulation_type,
        source_id=source_id,
        mirofish_simulation_id=mirofish_simulation_id,
        mirofish_report_id=mirofish_report_id,
        title=f"{simulation_type.title()} Analysis Report",
        status="generating",
    )
    db.add(report)
    await db.commit()

    try:
        if not mirofish_report_id:
            result = await client.generate_report(mirofish_simulation_id)
            mirofish_report_id = result.get("report_id", "")
            task_id = result.get("task_id", "")
            report.mirofish_report_id = mirofish_report_id

            if task_id:
                await client.poll_report(task_id)

        if mirofish_report_id:
            report_data = await client.get_report(mirofish_report_id)
            report.content_markdown = report_data.get("content", "")
            report.sections = report_data.get("sections", [])
            report.title = report_data.get("title", report.title)

        report.status = "completed"
        await db.commit()
        await db.refresh(report)
        return report

    except Exception as e:
        logger.exception(f"Report generation failed: {report.id}")
        report.status = "failed"
        await db.commit()
        raise


async def chat_with_report(
    db: AsyncSession,
    client: MiroFishClient,
    report: Report,
    message: str,
) -> str:
    if not report.mirofish_simulation_id:
        raise ValueError("No simulation ID associated with this report")

    history = report.chat_history or []
    result = await client.chat_with_report(
        simulation_id=report.mirofish_simulation_id,
        message=message,
        history=history,
    )

    response_text = result.get("response", "") or result.get("message", "")

    # Update chat history
    history.append({"role": "user", "content": message})
    history.append({"role": "assistant", "content": response_text})
    report.chat_history = history
    await db.commit()

    return response_text
