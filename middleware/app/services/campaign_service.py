"""Campaign simulation orchestration — the core workflow engine."""

from __future__ import annotations

import uuid
import asyncio
import logging
from datetime import datetime

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.campaign import Campaign
from app.services.mirofish_client import MiroFishClient
from app.services.seed_builder import build_campaign_seed

logger = logging.getLogger(__name__)


async def create_campaign(db: AsyncSession, data: dict) -> Campaign:
    campaign = Campaign(
        id=str(uuid.uuid4()),
        **data,
        status="created",
        progress=0,
    )
    db.add(campaign)
    await db.commit()
    await db.refresh(campaign)
    return campaign


async def get_campaign(db: AsyncSession, campaign_id: str) -> Campaign | None:
    result = await db.execute(select(Campaign).where(Campaign.id == campaign_id))
    return result.scalar_one_or_none()


async def list_campaigns(db: AsyncSession) -> list[Campaign]:
    result = await db.execute(select(Campaign).order_by(Campaign.created_at.desc()))
    return list(result.scalars().all())


async def run_campaign_simulation(
    db: AsyncSession,
    client: MiroFishClient,
    campaign: Campaign,
    max_rounds: int = 10,
):
    """Execute the full campaign simulation pipeline.

    Steps:
    1. Build seed document from campaign parameters
    2. Upload to MiroFish (ontology generation)
    3. Build knowledge graph
    4. Create and prepare simulation
    5. Run simulation
    6. Collect results and compute marketing metrics
    7. Generate report
    """
    try:
        # Step 1: Build seed
        await _update_status(db, campaign, "building_seed", 5)
        seed_content, requirements = build_campaign_seed(
            product_name=campaign.product_name,
            company_name=campaign.company_name,
            product_category=campaign.product_category,
            campaign_type=campaign.campaign_type,
            campaign_description=campaign.campaign_description,
            target_audience=campaign.target_audience,
            key_messages=campaign.key_messages or [],
            channels=campaign.channels or ["Twitter", "Reddit"],
            budget_tier=campaign.budget_tier,
            market_context=campaign.market_context,
            audience_type=campaign.audience_type,
        )

        # Step 2: Upload seed and generate ontology
        await _update_status(db, campaign, "generating_ontology", 10)
        ontology_result = await client.create_ontology(
            file_content=seed_content.encode("utf-8"),
            filename=f"campaign_{campaign.id}.md",
            requirements=requirements,
        )
        project_id = ontology_result.get("project_id", "")
        campaign.mirofish_project_id = project_id
        await db.commit()

        # Step 3: Build knowledge graph
        await _update_status(db, campaign, "building_graph", 20)
        task_id = await client.build_graph(project_id)
        await client.poll_task(task_id, max_wait=300.0)
        await _update_status(db, campaign, "building_graph", 35)

        # Step 4: Create and prepare simulation
        await _update_status(db, campaign, "preparing_simulation", 40)
        sim_result = await client.create_simulation(project_id)
        simulation_id = sim_result.get("simulation_id", "")
        campaign.mirofish_simulation_id = simulation_id
        await db.commit()

        prep_task_id = await client.prepare_simulation(simulation_id)
        await client.poll_preparation(prep_task_id, max_wait=600.0)
        await _update_status(db, campaign, "preparing_simulation", 55)

        # Step 5: Run simulation
        await _update_status(db, campaign, "simulating", 60)
        platforms = campaign.channels or ["Twitter", "Reddit"]
        mf_platforms = [_map_channel_to_platform(c) for c in platforms]
        await client.start_simulation(
            simulation_id,
            platforms=list(set(mf_platforms)),
            max_rounds=max_rounds,
        )

        # Poll until simulation completes
        run_result = await client.poll_simulation_until_done(simulation_id, max_wait=600.0)
        await _update_status(db, campaign, "simulating", 80)

        # Step 6: Collect results
        await _update_status(db, campaign, "collecting_results", 85)
        posts = await client.get_posts(simulation_id)
        actions = await client.get_actions(simulation_id)
        agent_stats = await client.get_agent_stats(simulation_id)
        timeline = await client.get_timeline(simulation_id)

        metrics = _compute_marketing_metrics(posts, actions, agent_stats, timeline)

        # Step 7: Generate report
        await _update_status(db, campaign, "generating_report", 90)
        report_result = await client.generate_report(simulation_id)
        report_task_id = report_result.get("task_id", "")
        report_id = report_result.get("report_id", "")
        campaign.mirofish_report_id = report_id

        if report_task_id:
            await client.poll_report(report_task_id, max_wait=300.0)

        report_data = {}
        if report_id:
            report_data = await client.get_report(report_id)

        # Save results
        campaign.results = {
            "metrics": metrics,
            "posts_count": len(posts),
            "sample_posts": posts[:20] if posts else [],
            "agent_stats": agent_stats,
            "timeline": timeline,
            "report": report_data.get("content", ""),
            "report_sections": report_data.get("sections", []),
        }
        await _update_status(db, campaign, "completed", 100)

    except Exception as e:
        logger.exception(f"Campaign simulation failed: {campaign.id}")
        campaign.status = "failed"
        campaign.error_message = str(e)
        await db.commit()


def _map_channel_to_platform(channel: str) -> str:
    mapping = {
        "twitter": "twitter",
        "x": "twitter",
        "reddit": "reddit",
        "social media": "twitter",
        "social": "twitter",
    }
    return mapping.get(channel.lower(), "twitter")


def _compute_marketing_metrics(
    posts: list, actions: list, agent_stats: dict, timeline: list
) -> dict:
    total_posts = len(posts)
    total_actions = len(actions)

    # Engagement rate
    unique_agents = set()
    for p in posts:
        if isinstance(p, dict) and "agent_id" in p:
            unique_agents.add(p["agent_id"])
    for a in actions:
        if isinstance(a, dict) and "agent_id" in a:
            unique_agents.add(a["agent_id"])

    # Simple sentiment estimation from post content
    positive_keywords = {"love", "great", "amazing", "excellent", "fantastic", "recommend", "best", "awesome", "impressed", "happy"}
    negative_keywords = {"hate", "terrible", "awful", "worst", "disappointed", "bad", "waste", "horrible", "avoid", "scam"}

    positive_count = 0
    negative_count = 0
    neutral_count = 0

    for p in posts:
        content = ""
        if isinstance(p, dict):
            content = str(p.get("content", "") or p.get("text", "")).lower()
        elif isinstance(p, str):
            content = p.lower()

        has_pos = any(kw in content for kw in positive_keywords)
        has_neg = any(kw in content for kw in negative_keywords)

        if has_pos and not has_neg:
            positive_count += 1
        elif has_neg and not has_pos:
            negative_count += 1
        else:
            neutral_count += 1

    total_sentiment = positive_count + negative_count + neutral_count or 1

    # Action type breakdown
    action_types: dict[str, int] = {}
    for a in actions:
        if isinstance(a, dict):
            atype = a.get("action_type", a.get("type", "unknown"))
            action_types[atype] = action_types.get(atype, 0) + 1

    # Virality: repost/share ratio
    share_actions = action_types.get("repost", 0) + action_types.get("share", 0) + action_types.get("retweet", 0)
    virality_score = (share_actions / total_posts * 100) if total_posts > 0 else 0

    return {
        "total_posts": total_posts,
        "total_actions": total_actions,
        "unique_agents_engaged": len(unique_agents),
        "engagement_rate": round(total_actions / max(len(unique_agents), 1) * 100, 1),
        "sentiment": {
            "positive": round(positive_count / total_sentiment * 100, 1),
            "negative": round(negative_count / total_sentiment * 100, 1),
            "neutral": round(neutral_count / total_sentiment * 100, 1),
        },
        "action_breakdown": action_types,
        "virality_score": round(virality_score, 1),
        "rounds_completed": len(timeline),
    }


async def _update_status(db: AsyncSession, campaign: Campaign, status: str, progress: int):
    campaign.status = status
    campaign.progress = progress
    campaign.updated_at = datetime.utcnow()
    await db.commit()
