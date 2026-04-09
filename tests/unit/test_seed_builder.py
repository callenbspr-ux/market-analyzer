"""Unit tests for the seed builder service."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent / "middleware"))

from app.services.seed_builder import build_campaign_seed, build_sentiment_seed, build_competitor_seed
from app.templates.persona_library import get_personas_for_audience, format_personas_for_seed, PERSONAS


def test_build_campaign_seed_returns_content_and_requirements():
    content, requirements = build_campaign_seed(
        product_name="TestWidget",
        company_name="TestCorp",
        product_category="Tech",
        campaign_type="social_media",
        campaign_description="A new widget launch",
        target_audience="Young adults 18-35",
        key_messages=["Innovative", "Affordable"],
        channels=["Twitter", "Reddit"],
        budget_tier="medium",
    )
    assert "TestWidget" in content
    assert "TestCorp" in content
    assert "Innovative" in content
    assert "TestWidget" in requirements
    assert len(content) > 100


def test_build_campaign_seed_with_empty_messages():
    content, requirements = build_campaign_seed(
        product_name="Widget",
        company_name="Corp",
        product_category="Tech",
        campaign_type="promotion",
        campaign_description="Promo",
        target_audience="Everyone",
        key_messages=[],
        channels=["Twitter"],
    )
    assert "Widget" in content
    assert isinstance(requirements, str)


def test_build_sentiment_seed():
    content, requirements = build_sentiment_seed(
        brand_name="SuperBrand",
        product_description="A leading consumer brand",
        recent_news=["Launched new product line", "CEO interview"],
        target_demographics="Adults 25-50",
        industry="Consumer goods",
    )
    assert "SuperBrand" in content
    assert "Launched new product line" in content
    assert "SuperBrand" in requirements


def test_build_sentiment_seed_empty_news():
    content, requirements = build_sentiment_seed(
        brand_name="NoBrand",
        product_description="Nothing special",
        recent_news=[],
    )
    assert "NoBrand" in content
    assert "No specific recent news" in content


def test_build_competitor_seed():
    content, requirements = build_competitor_seed(
        your_brand="OurBrand",
        your_position="Market leader in X",
        competitors=[
            {"name": "Rival1", "position": "Challenger", "recent_moves": ["Price cut", "New feature"]},
            {"name": "Rival2", "position": "Newcomer", "recent_moves": ["Launched product"]},
        ],
    )
    assert "OurBrand" in content
    assert "Rival1" in content
    assert "Rival2" in content
    assert "Price cut" in content
    assert "Rival1" in requirements


def test_get_personas_general():
    personas = get_personas_for_audience("general")
    assert len(personas) == len(PERSONAS)


def test_get_personas_b2b():
    personas = get_personas_for_audience("b2b")
    assert len(personas) == 3
    names = [p["name"] for p in personas]
    assert "Corporate/B2B Buyer" in names


def test_get_personas_unknown_falls_back_to_general():
    personas = get_personas_for_audience("nonexistent")
    assert len(personas) == len(PERSONAS)


def test_format_personas_for_seed():
    personas = get_personas_for_audience("b2b")
    text = format_personas_for_seed(personas)
    assert "Consumer Segment 1" in text
    assert "Corporate/B2B Buyer" in text
    assert "Age Range" in text
