
from datetime import datetime

from fastapi.testclient import TestClient

from backend.app.main import app
from backend.app.schemas.ai_director import AIDirectorOverview


client = TestClient(app)

ENDPOINT = "/api/v1/ai-director/overview"


def get_overview():
    response = client.get(ENDPOINT)

    assert response.status_code == 200

    return response.json()


def test_ai_director_overview_returns_200():
    response = client.get(ENDPOINT)

    assert response.status_code == 200


def test_ai_director_overview_matches_schema():
    data = get_overview()

    overview = AIDirectorOverview.model_validate(data)

    assert overview is not None


def test_ai_director_generated_at_is_valid_datetime():
    data = get_overview()

    generated_at = data["generated_at"]

    parsed_datetime = datetime.fromisoformat(
        generated_at.replace("Z", "+00:00")
    )

    assert parsed_datetime is not None


def test_ai_director_contains_valid_overall_status():
    data = get_overview()

    assert data["overall_status"] in {
        "HEALTHY",
        "WARNING",
        "CRITICAL",
    }


def test_ai_director_contains_ozon_and_wb_metrics():
    data = get_overview()

    marketplaces = data["marketplaces"]

    marketplace_names = {
        item["marketplace"] for item in marketplaces
    }

    assert marketplace_names == {"OZON", "WB"}
    assert len(marketplaces) == 2


def test_ai_director_metrics_are_non_negative():
    data = get_overview()

    metrics = data["metrics"]

    for name, value in metrics.items():
        assert value >= 0, (
            f"Metric '{name}' must not be negative. "
            f"Actual value: {value}"
        )

    assert 0 <= metrics["on_time_delivery_rate"] <= 100


def test_ai_director_recommendation_counts_are_correct():
    data = get_overview()

    recommendations = data["recommendations"]

    high_count = sum(
        item["priority"] == "HIGH"
        for item in recommendations
    )

    medium_count = sum(
        item["priority"] == "MEDIUM"
        for item in recommendations
    )

    low_count = sum(
        item["priority"] == "LOW"
        for item in recommendations
    )

    assert data["total_recommendations"] == len(recommendations)

    assert data["high_priority_recommendations"] == high_count
    assert data["medium_priority_recommendations"] == medium_count
    assert data["low_priority_recommendations"] == low_count


def test_ai_director_recommendations_require_human_approval():
    data = get_overview()

    for recommendation in data["recommendations"]:
        assert recommendation["requires_approval"] is True


def test_ai_director_decision_mode_is_human_approval():
    data = get_overview()

    assert data["decision_mode"] == "HUMAN_APPROVAL"


def test_ai_director_recommendations_have_required_content():
    data = get_overview()

    for recommendation in data["recommendations"]:
        assert recommendation["recommendation_id"]
        assert recommendation["title"]
        assert recommendation["description"]
        assert recommendation["suggested_action"]
        assert recommendation["rationale"]
