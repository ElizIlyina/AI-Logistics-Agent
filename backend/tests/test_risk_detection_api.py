
from datetime import datetime, timezone, timedelta
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from backend.app.main import app
import backend.app.services.risk_detection_service as risk_service_module
from backend.app.services.risk_detection_service import RiskDetectionService


client = TestClient(app)


# ==========================================
# API TESTS
# ==========================================

def test_risk_detection_returns_200():
    response = client.get("/api/v1/risks/overview")

    assert response.status_code == 200


def test_risk_detection_response_structure():
    response = client.get("/api/v1/risks/overview")

    data = response.json()

    assert "total_risks" in data
    assert "high_risks" in data
    assert "medium_risks" in data
    assert "risks" in data


def test_total_risks_matches_risks_list():
    response = client.get("/api/v1/risks/overview")

    data = response.json()

    assert data["total_risks"] == len(data["risks"])


def test_risk_priorities_match_summary():
    response = client.get("/api/v1/risks/overview")

    data = response.json()

    actual_high = sum(
        1 for risk in data["risks"]
        if risk["priority"] == "HIGH"
    )

    actual_medium = sum(
        1 for risk in data["risks"]
        if risk["priority"] == "MEDIUM"
    )

    assert actual_high == data["high_risks"]
    assert actual_medium == data["medium_risks"]


def test_overdue_delivery_risks_have_high_priority():
    response = client.get("/api/v1/risks/overview")

    assert response.status_code == 200

    risks = response.json()["risks"]

    overdue_risks = [
        risk for risk in risks
        if risk["risk_type"] == "OVERDUE_DELIVERY"
    ]

    # Количество зависит от текущей даты и mock data.
    assert len(overdue_risks) >= 1

    for risk in overdue_risks:
        assert risk["priority"] == "HIGH"


def test_incident_risks_have_medium_priority():
    response = client.get("/api/v1/risks/overview")

    assert response.status_code == 200

    risks = response.json()["risks"]

    incident_risks = [
        risk for risk in risks
        if risk["risk_type"] == "ORDER_INCIDENT"
    ]

    for risk in incident_risks:
        assert risk["priority"] == "MEDIUM"


def test_risk_records_have_required_fields():
    response = client.get("/api/v1/risks/overview")

    risks = response.json()["risks"]

    required_fields = {
        "order_id",
        "marketplace",
        "risk_type",
        "priority",
        "description",
        "detected_at"
    }

    for risk in risks:
        assert required_fields.issubset(risk.keys())

        assert risk["marketplace"] in ("OZON", "WB")

        assert risk["risk_type"] in (
            "OVERDUE_DELIVERY",
            "DELIVERY_DEADLINE_APPROACHING",
            "ORDER_INCIDENT"
        )

        assert risk["priority"] in ("HIGH", "MEDIUM")


def test_detected_at_contains_timezone():
    response = client.get("/api/v1/risks/overview")

    risks = response.json()["risks"]

    for risk in risks:
        detected_at = datetime.fromisoformat(
            risk["detected_at"].replace("Z", "+00:00")
        )

        assert detected_at.tzinfo is not None


# ==========================================
# SERVICE TESTS WITH FIXED TIME
# ==========================================

FIXED_NOW = datetime(
    2026,
    11,
    11,
    9,
    0,
    0,
    tzinfo=timezone.utc
)


class FrozenDateTime(datetime):
    """Provides fixed time for deterministic tests."""

    @classmethod
    def now(cls, tz=None):
        return FIXED_NOW


def create_test_order(
    order_id="TEST-001",
    status="IN_DELIVERY",
    delivery_deadline=None,
    incident=None
):
    """Creates an isolated test order."""

    return SimpleNamespace(
        order_id=order_id,
        marketplace="OZON",
        status=status,
        delivery_deadline=delivery_deadline,
        incident=incident
    )


def create_risk_service(monkeypatch, orders):
    """Creates RiskDetectionService with controlled test data."""

    monkeypatch.setattr(
        risk_service_module,
        "datetime",
        FrozenDateTime
    )

    service = RiskDetectionService()

    service.order_service = SimpleNamespace(
        get_all_orders=lambda: orders
    )

    return service


# ==========================================
# DEADLINE RISK TESTS
# ==========================================

def test_deadline_in_12_hours_creates_medium_risk(monkeypatch):
    order = create_test_order(
        delivery_deadline=FIXED_NOW + timedelta(hours=12)
    )

    service = create_risk_service(monkeypatch, [order])

    risks = service.detect_risks()

    assert len(risks) == 1
    assert risks[0]["risk_type"] == "DELIVERY_DEADLINE_APPROACHING"
    assert risks[0]["priority"] == "MEDIUM"


def test_deadline_in_30_hours_creates_no_risk(monkeypatch):
    order = create_test_order(
        delivery_deadline=FIXED_NOW + timedelta(hours=30)
    )

    service = create_risk_service(monkeypatch, [order])

    risks = service.detect_risks()

    assert risks == []


def test_expired_deadline_creates_high_risk(monkeypatch):
    order = create_test_order(
        delivery_deadline=FIXED_NOW - timedelta(hours=1)
    )

    service = create_risk_service(monkeypatch, [order])

    risks = service.detect_risks()

    assert len(risks) == 1
    assert risks[0]["risk_type"] == "OVERDUE_DELIVERY"
    assert risks[0]["priority"] == "HIGH"


def test_deadline_equal_to_current_time_is_overdue(monkeypatch):
    order = create_test_order(
        delivery_deadline=FIXED_NOW
    )

    service = create_risk_service(monkeypatch, [order])

    risks = service.detect_risks()

    assert len(risks) == 1
    assert risks[0]["risk_type"] == "OVERDUE_DELIVERY"
    assert risks[0]["priority"] == "HIGH"


# ==========================================
# INACTIVE ORDER TESTS
# ==========================================

@pytest.mark.parametrize(
    "status",
    ["DELIVERED", "CANCELLED"]
)
def test_inactive_order_has_no_deadline_risk(monkeypatch, status):
    order = create_test_order(
        status=status,
        delivery_deadline=FIXED_NOW + timedelta(hours=2)
    )

    service = create_risk_service(monkeypatch, [order])

    risks = service.detect_risks()

    deadline_risks = [
        risk for risk in risks
        if risk["risk_type"] in (
            "OVERDUE_DELIVERY",
            "DELIVERY_DEADLINE_APPROACHING"
        )
    ]

    assert deadline_risks == []


# ==========================================
# INCIDENT RISK TESTS
# ==========================================

def test_order_can_have_deadline_and_incident_risks(monkeypatch):
    order = create_test_order(
        delivery_deadline=FIXED_NOW + timedelta(hours=12),
        incident="ADDRESS_PROBLEM"
    )

    service = create_risk_service(monkeypatch, [order])

    risks = service.detect_risks()

    assert len(risks) == 2

    risk_types = {
        risk["risk_type"]
        for risk in risks
    }

    assert risk_types == {
        "DELIVERY_DEADLINE_APPROACHING",
        "ORDER_INCIDENT"
    }

    priorities = {
        risk["risk_type"]: risk["priority"]
        for risk in risks
    }

    assert priorities["DELIVERY_DEADLINE_APPROACHING"] == "MEDIUM"
    assert priorities["ORDER_INCIDENT"] == "MEDIUM"
