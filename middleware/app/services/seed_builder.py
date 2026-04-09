"""Builds seed documents from marketing inputs for MiroFish ingestion."""

from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

from app.templates.persona_library import get_personas_for_audience, format_personas_for_seed

SEED_TEMPLATES_DIR = Path("/app/seed_templates")
# Fallback for local development
LOCAL_TEMPLATES_DIR = Path(__file__).parent.parent.parent.parent / "seed_templates"


def _get_template_dir() -> Path:
    if SEED_TEMPLATES_DIR.exists():
        return SEED_TEMPLATES_DIR
    return LOCAL_TEMPLATES_DIR


def _get_jinja_env() -> Environment:
    template_dir = _get_template_dir()
    return Environment(
        loader=FileSystemLoader(str(template_dir)),
        autoescape=select_autoescape([]),
    )


def build_campaign_seed(
    product_name: str,
    company_name: str,
    product_category: str,
    campaign_type: str,
    campaign_description: str,
    target_audience: str,
    key_messages: list[str],
    channels: list[str],
    budget_tier: str = "medium",
    market_context: str = "",
    audience_type: str = "general",
) -> tuple[str, str]:
    """Build a campaign simulation seed document.

    Returns (seed_content, requirements_text).
    """
    personas = get_personas_for_audience(audience_type)
    persona_text = format_personas_for_seed(personas)

    env = _get_jinja_env()
    try:
        template = env.get_template("campaign/social_media_launch.md")
        seed = template.render(
            product_name=product_name,
            company_name=company_name,
            product_category=product_category,
            campaign_type=campaign_type,
            campaign_description=campaign_description,
            target_audience=target_audience,
            key_messages="\n".join(f"- {m}" for m in key_messages),
            channels=", ".join(channels),
            budget_tier=budget_tier,
            market_context=market_context or f"The {product_category} market is competitive with several established players.",
            persona_definitions=persona_text,
        )
    except Exception:
        seed = _build_campaign_seed_inline(
            product_name, company_name, product_category, campaign_type,
            campaign_description, target_audience, key_messages, channels,
            budget_tier, market_context, persona_text,
        )

    requirements = (
        f"Simulate how diverse consumers react to {company_name}'s {campaign_type} campaign "
        f"for {product_name} across social media platforms ({', '.join(channels)}). "
        f"Track: engagement patterns, sentiment shifts, information spread, purchase intent signals, "
        f"and viral potential. Budget tier: {budget_tier}."
    )

    return seed, requirements


def build_sentiment_seed(
    brand_name: str,
    product_description: str,
    recent_news: list[str],
    target_demographics: str = "",
    industry: str = "",
    audience_type: str = "general",
) -> tuple[str, str]:
    """Build a sentiment analysis seed document."""
    personas = get_personas_for_audience(audience_type)
    persona_text = format_personas_for_seed(personas)

    news_text = "\n".join(f"- {n}" for n in recent_news) if recent_news else "No specific recent news."

    seed = f"""# Brand Sentiment Analysis: {brand_name}

## Industry Context
{industry or 'General consumer market'}

## Brand Overview
{product_description}

## Recent News and Events
{news_text}

## Target Demographics
{target_demographics or 'General population across age groups and income levels'}

## Consumer Population
The following consumer segments are active in evaluating this brand:

{persona_text}

## Simulation Requirements
Simulate authentic social media discussions about {brand_name} among diverse consumer segments.
Each agent should express genuine opinions based on their personality, values, and the available information.
Track: overall sentiment distribution, key sentiment drivers, brand perception themes, and emerging narratives.
"""

    requirements = (
        f"Simulate social media discussions about {brand_name} among diverse consumers. "
        f"Agents should form and express genuine opinions. Track sentiment distribution, "
        f"key drivers of positive and negative sentiment, and emerging brand narratives."
    )

    return seed, requirements


def build_competitor_seed(
    your_brand: str,
    your_position: str,
    competitors: list[dict],
    market_context: str = "",
    audience_type: str = "general",
) -> tuple[str, str]:
    """Build a competitor analysis seed document.

    competitors: list of dicts with keys: name, position, recent_moves
    """
    personas = get_personas_for_audience(audience_type)
    persona_text = format_personas_for_seed(personas)

    competitor_sections = []
    for c in competitors:
        moves = "\n".join(f"  - {m}" for m in c.get("recent_moves", []))
        competitor_sections.append(
            f"### {c['name']}\n"
            f"- **Market Position:** {c.get('position', 'Established player')}\n"
            f"- **Recent Moves:**\n{moves}\n"
        )
    competitor_text = "\n".join(competitor_sections)

    seed = f"""# Competitive Market Analysis

## Market Overview
{market_context or 'A competitive market with multiple established players and emerging challengers.'}

## Your Brand: {your_brand}
**Current Position:** {your_position}

## Competitors
{competitor_text}

## Consumer Population
The following consumer segments are making purchasing decisions in this market:

{persona_text}

## Simulation Requirements
Simulate a competitive marketplace where consumers discuss, compare, and choose between {your_brand} and its competitors.
Agents should react to recent competitive moves, express brand preferences, and signal purchase intent.
Track: brand mention frequency, preference shifts, market share indicators, and optimal counter-strategies.
"""

    competitor_names = [c["name"] for c in competitors]
    requirements = (
        f"Simulate competitive market dynamics between {your_brand} and "
        f"{', '.join(competitor_names)}. Consumers should compare brands, react to recent moves, "
        f"and signal purchase preferences. Track market share indicators and strategic insights."
    )

    return seed, requirements


def _build_campaign_seed_inline(
    product_name, company_name, product_category, campaign_type,
    campaign_description, target_audience, key_messages, channels,
    budget_tier, market_context, persona_text,
):
    """Fallback inline template when file templates aren't available."""
    messages_text = "\n".join(f"- {m}" for m in key_messages)
    return f"""# Market Context: {product_category} Industry

## Current Market Landscape
{market_context or f'The {product_category} market is competitive with several established players.'}

## Breaking News
{company_name} has launched a new {campaign_type} campaign for {product_name}.

### Campaign Details
{campaign_description}

### Target Audience
{target_audience}

### Key Messages
{messages_text}

### Channels
{', '.join(channels)}

### Budget Tier
{budget_tier}

## Consumer Population
The following consumer segments are active in this market:

{persona_text}

## Simulation Requirements
Simulate how diverse consumers react to this campaign across social media.
Track: engagement patterns, sentiment shifts, information spread, purchase intent signals.
Platforms: {', '.join(channels)}
"""
