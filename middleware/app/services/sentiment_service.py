"""Sentiment analysis simulation orchestration."""

from __future__ import annotations

import uuid
import logging
from datetime import datetime

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, Column, String, Text, DateTime, Integer, JSON

from app.database import Base
from app.services.mirofish_client import MiroFishClient
from app.services.seed_builder import build_sentiment_seed

logger = logging.getLogger(__name__)


class SentimentAnalysis(Base):
    __tablename__ = "sentiment_analyses"

    id = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    brand_name = Column(String, nullable=False)
    product_description = Column(Text, default="")
    recent_news = Column(JSON, default=list)
    target_demographics = Column(String, default="")
    industry = Column(String, default="")
    audience_type = Column(String, default="general")

    mirofish_project_id = Column(String, nullable=True)
    mirofish_simulation_id = Column(String, nullable=True)
    mirofish_report_id = Column(String, nullable=True)

    status = Column(String, default="created")
    error_message = Column(Text, nullable=True)
    progress = Column(Integer, default=0)
    results = Column(JSON, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


async def create_sentiment_analysis(db: AsyncSession, data: dict) -> SentimentAnalysis:
    analysis = SentimentAnalysis(id=str(uuid.uuid4()), **data, status="created", progress=0)
    db.add(analysis)
    await db.commit()
    await db.refresh(analysis)
    return analysis


async def get_sentiment_analysis(db: AsyncSession, analysis_id: str) -> SentimentAnalysis | None:
    result = await db.execute(select(SentimentAnalysis).where(SentimentAnalysis.id == analysis_id))
    return result.scalar_one_or_none()


async def list_sentiment_analyses(db: AsyncSession) -> list[SentimentAnalysis]:
    result = await db.execute(select(SentimentAnalysis).order_by(SentimentAnalysis.created_at.desc()))
    return list(result.scalars().all())


async def run_sentiment_simulation(
    db: AsyncSession,
    client: MiroFishClient,
    analysis: SentimentAnalysis,
    max_rounds: int = 10,
):
    try:
        # Build seed
        await _update(db, analysis, "building_seed", 5)
        seed_content, requirements = build_sentiment_seed(
            brand_name=analysis.brand_name,
            product_description=analysis.product_description,
            recent_news=analysis.recent_news or [],
            target_demographics=analysis.target_demographics,
            industry=analysis.industry,
            audience_type=analysis.audience_type,
        )

        # Upload and build graph
        await _update(db, analysis, "generating_ontology", 10)
        ontology = await client.create_ontology(
            seed_content.encode("utf-8"),
            f"sentiment_{analysis.id}.md",
            requirements,
        )
        project_id = ontology.get("project_id", "")
        analysis.mirofish_project_id = project_id
        await db.commit()

        await _update(db, analysis, "building_graph", 20)
        task_id = await client.build_graph(project_id)
        await client.poll_task(task_id)

        # Simulate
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

        # Interview all agents
        await _update(db, analysis, "interviewing_agents", 80)
        interview_question = (
            f"What is your honest opinion of {analysis.brand_name}? "
            f"What do you like or dislike about it, and would you recommend it to others? Why?"
        )
        interviews = await client.interview_all(simulation_id, interview_question)

        # Collect results
        await _update(db, analysis, "collecting_results", 85)
        posts = await client.get_posts(simulation_id)
        agent_stats = await client.get_agent_stats(simulation_id)

        sentiment_results = _analyze_sentiment(interviews, posts)

        # Generate report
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
            **sentiment_results,
            "interviews_count": len(interviews),
            "sample_interviews": interviews[:10] if interviews else [],
            "posts_count": len(posts),
            "report": report_data.get("content", ""),
        }
        await _update(db, analysis, "completed", 100)

    except Exception as e:
        logger.exception(f"Sentiment analysis failed: {analysis.id}")
        analysis.status = "failed"
        analysis.error_message = str(e)
        await db.commit()


def _analyze_sentiment(interviews: list, posts: list) -> dict:
    positive_keywords = {"love", "great", "amazing", "excellent", "recommend", "best", "impressed", "quality", "reliable", "trust"}
    negative_keywords = {"hate", "terrible", "awful", "worst", "disappointed", "overpriced", "poor", "avoid", "misleading", "broken"}

    sentiments = {"positive": 0, "negative": 0, "neutral": 0, "mixed": 0}
    drivers: dict[str, int] = {}

    all_texts = []
    for item in interviews:
        text = ""
        if isinstance(item, dict):
            text = str(item.get("response", "") or item.get("answer", ""))
        elif isinstance(item, str):
            text = item
        if text:
            all_texts.append(text)

    for text in all_texts:
        lower = text.lower()
        has_pos = any(kw in lower for kw in positive_keywords)
        has_neg = any(kw in lower for kw in negative_keywords)

        if has_pos and has_neg:
            sentiments["mixed"] += 1
        elif has_pos:
            sentiments["positive"] += 1
        elif has_neg:
            sentiments["negative"] += 1
        else:
            sentiments["neutral"] += 1

        # Extract driver themes
        driver_keywords = {
            "price": ["price", "cost", "expensive", "cheap", "affordable", "overpriced", "value"],
            "quality": ["quality", "reliable", "durable", "well-made", "craftsmanship", "premium"],
            "brand_image": ["brand", "reputation", "image", "prestige", "trusted", "known"],
            "innovation": ["innovative", "new", "cutting-edge", "technology", "advanced", "modern"],
            "customer_service": ["service", "support", "help", "responsive", "warranty"],
            "design": ["design", "look", "aesthetic", "beautiful", "sleek", "style"],
        }
        for driver, keywords in driver_keywords.items():
            if any(kw in lower for kw in keywords):
                drivers[driver] = drivers.get(driver, 0) + 1

    total = sum(sentiments.values()) or 1
    return {
        "sentiment_distribution": {
            k: round(v / total * 100, 1) for k, v in sentiments.items()
        },
        "sentiment_counts": sentiments,
        "key_drivers": dict(sorted(drivers.items(), key=lambda x: x[1], reverse=True)),
        "total_responses": len(all_texts),
    }


async def _update(db: AsyncSession, analysis: SentimentAnalysis, status: str, progress: int):
    analysis.status = status
    analysis.progress = progress
    analysis.updated_at = datetime.utcnow()
    await db.commit()
