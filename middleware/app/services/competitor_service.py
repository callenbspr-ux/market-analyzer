"""Competitor analysis simulation orchestration."""

from __future__ import annotations

import uuid
import logging
from datetime import datetime

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.competitor import CompetitorAnalysis
from app.services.mirofish_client import MiroFishClient
from app.services.seed_builder import build_competitor_seed

logger = logging.getLogger(__name__)


async def create_competitor_analysis(db: AsyncSession, data: dict) -> CompetitorAnalysis:
    analysis = CompetitorAnalysis(id=str(uuid.uuid4()), **data, status="created", progress=0)
    db.add(analysis)
    await db.commit()
    await db.refresh(analysis)
    return analysis


async def get_competitor_analysis(db: AsyncSession, analysis_id: str) -> CompetitorAnalysis | None:
    result = await db.execute(select(CompetitorAnalysis).where(CompetitorAnalysis.id == analysis_id))
    return result.scalar_one_or_none()


async def list_competitor_analyses(db: AsyncSession) -> list[CompetitorAnalysis]:
    result = await db.execute(select(CompetitorAnalysis).order_by(CompetitorAnalysis.created_at.desc()))
    return list(result.scalars().all())


async def run_competitor_simulation(
    db: AsyncSession,
    client: MiroFishClient,
    analysis: CompetitorAnalysis,
    max_rounds: int = 10,
):
    try:
        await _update(db, analysis, "building_seed", 5)
        seed_content, requirements = build_competitor_seed(
            your_brand=analysis.your_brand,
            your_position=analysis.your_position,
            competitors=analysis.competitors or [],
            market_context=analysis.market_context,
            audience_type=analysis.audience_type,
        )

        await _update(db, analysis, "generating_ontology", 10)
        ontology = await client.create_ontology(
            seed_content.encode("utf-8"),
            f"competitor_{analysis.id}.md",
            requirements,
        )
        project_id = ontology.get("project_id", "")
        analysis.mirofish_project_id = project_id
        await db.commit()

        await _update(db, analysis, "building_graph", 20)
        task_id = await client.build_graph(project_id)
        await client.poll_task(task_id)

        await _update(db, analysis, "preparing_simulation", 40)
        sim = await client.create_simulation(project_id)
        simulation_id = sim.get("simulation_id", "")
        analysis.mirofish_simulation_id = simulation_id
        await db.commit()

        prep_id = await client.prepare_simulation(simulation_id)
        await client.poll_preparation(prep_id)

        await _update(db, analysis, "simulating", 60)
        await client.start_simulation(simulation_id, platforms=["twitter", "reddit"], max_rounds=max_rounds)
        await client.poll_simulation_until_done(simulation_id)

        # Interview agents about brand preferences
        await _update(db, analysis, "interviewing_agents", 80)
        competitor_names = [c.get("name", "") for c in (analysis.competitors or [])]
        brands_list = ", ".join([analysis.your_brand] + competitor_names)
        interview_q = (
            f"Among these brands: {brands_list} — which would you choose and why? "
            f"What are the strengths and weaknesses of each?"
        )
        interviews = await client.interview_all(simulation_id, interview_q)

        await _update(db, analysis, "collecting_results", 85)
        posts = await client.get_posts(simulation_id)
        actions = await client.get_actions(simulation_id)
        timeline = await client.get_timeline(simulation_id)

        competitive_results = _analyze_competitive_landscape(
            analysis.your_brand, competitor_names, interviews, posts, actions, timeline
        )

        await _update(db, analysis, "generating_report", 90)
        report_result = await client.generate_report(simulation_id)
        report_id = report_result.get("report_id", "")
        report_task_id = report_result.get("task_id", "")
        analysis.mirofish_report_id = report_id

        if report_task_id:
            await client.poll_report(report_task_id)

        report_data = {}
        if report_id:
            report_data = await client.get_report(report_id)

        analysis.results = {
            **competitive_results,
            "interviews_count": len(interviews),
            "sample_interviews": interviews[:10] if interviews else [],
            "posts_count": len(posts),
            "report": report_data.get("content", ""),
        }
        await _update(db, analysis, "completed", 100)

    except Exception as e:
        logger.exception(f"Competitor analysis failed: {analysis.id}")
        analysis.status = "failed"
        analysis.error_message = str(e)
        await db.commit()


def _analyze_competitive_landscape(
    your_brand: str,
    competitor_names: list[str],
    interviews: list,
    posts: list,
    actions: list,
    timeline: list,
) -> dict:
    all_brands = [your_brand] + competitor_names
    brand_mentions: dict[str, int] = {b: 0 for b in all_brands}
    brand_positive: dict[str, int] = {b: 0 for b in all_brands}
    brand_negative: dict[str, int] = {b: 0 for b in all_brands}
    brand_chosen: dict[str, int] = {b: 0 for b in all_brands}

    positive_kw = {"love", "best", "prefer", "choose", "great", "excellent", "recommend", "superior"}
    negative_kw = {"worst", "avoid", "terrible", "overpriced", "disappointing", "inferior", "bad"}

    all_texts = []
    for item in interviews:
        text = ""
        if isinstance(item, dict):
            text = str(item.get("response", "") or item.get("answer", ""))
        elif isinstance(item, str):
            text = item
        if text:
            all_texts.append(text)

    for p in posts:
        if isinstance(p, dict):
            all_texts.append(str(p.get("content", "") or p.get("text", "")))

    for text in all_texts:
        lower = text.lower()
        for brand in all_brands:
            brand_lower = brand.lower()
            if brand_lower in lower:
                brand_mentions[brand] += 1

                # Check sentiment near brand mention
                idx = lower.find(brand_lower)
                window = lower[max(0, idx - 50): idx + len(brand_lower) + 50]
                if any(kw in window for kw in positive_kw):
                    brand_positive[brand] += 1
                if any(kw in window for kw in negative_kw):
                    brand_negative[brand] += 1

        # Check for explicit choice language
        for brand in all_brands:
            if any(phrase in text.lower() for phrase in [f"choose {brand.lower()}", f"prefer {brand.lower()}", f"go with {brand.lower()}"]):
                brand_chosen[brand] += 1

    total_mentions = sum(brand_mentions.values()) or 1
    market_share_estimate = {b: round(v / total_mentions * 100, 1) for b, v in brand_mentions.items()}

    return {
        "market_share_estimate": market_share_estimate,
        "brand_mentions": brand_mentions,
        "brand_sentiment": {
            b: {
                "positive": brand_positive[b],
                "negative": brand_negative[b],
                "net": brand_positive[b] - brand_negative[b],
            }
            for b in all_brands
        },
        "brand_chosen": brand_chosen,
        "rounds_analyzed": len(timeline),
    }


async def _update(db: AsyncSession, analysis: CompetitorAnalysis, status: str, progress: int):
    analysis.status = status
    analysis.progress = progress
    analysis.updated_at = datetime.utcnow()
    await db.commit()
