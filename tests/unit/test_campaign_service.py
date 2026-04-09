"""Unit tests for campaign service metric computation."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent / "middleware"))

from app.services.campaign_service import _compute_marketing_metrics


def test_compute_metrics_basic():
    posts = [
        {"content": "I love this new product!", "agent_id": "a1"},
        {"content": "This is terrible, avoid it", "agent_id": "a2"},
        {"content": "Interesting launch", "agent_id": "a3"},
    ]
    actions = [
        {"agent_id": "a1", "action_type": "post"},
        {"agent_id": "a1", "action_type": "repost"},
        {"agent_id": "a2", "action_type": "post"},
        {"agent_id": "a3", "action_type": "like"},
    ]
    agent_stats = {}
    timeline = [{"round": 1}, {"round": 2}]

    metrics = _compute_marketing_metrics(posts, actions, agent_stats, timeline)

    assert metrics["total_posts"] == 3
    assert metrics["total_actions"] == 4
    assert metrics["unique_agents_engaged"] == 3
    assert metrics["sentiment"]["positive"] > 0
    assert metrics["sentiment"]["negative"] > 0
    assert metrics["rounds_completed"] == 2
    assert metrics["virality_score"] > 0  # repost action exists


def test_compute_metrics_empty():
    metrics = _compute_marketing_metrics([], [], {}, [])
    assert metrics["total_posts"] == 0
    assert metrics["total_actions"] == 0
    assert metrics["engagement_rate"] == 0.0
    assert metrics["virality_score"] == 0.0


def test_compute_metrics_all_positive():
    posts = [
        {"content": "Amazing product, love it!", "agent_id": "a1"},
        {"content": "Great quality, excellent value", "agent_id": "a2"},
    ]
    metrics = _compute_marketing_metrics(posts, [], {}, [])
    assert metrics["sentiment"]["positive"] > metrics["sentiment"]["negative"]


def test_compute_metrics_string_posts():
    posts = ["This is great!", "Terrible product", "meh"]
    metrics = _compute_marketing_metrics(posts, [], {}, [])
    assert metrics["total_posts"] == 3
    assert metrics["sentiment"]["positive"] > 0
    assert metrics["sentiment"]["negative"] > 0
