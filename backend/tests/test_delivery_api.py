
from datetime import datetime, timezone

from fastapi.testclient import TestClient

from backend.app.main import app
from backend.app.api import delivery as delivery_api
from backend.app.schemas.delivery import (
    DeliveryOverview,
    DeliveryOrderSLA,
    DeliveryMarketplacesResponse,
    MarketplaceDeliveryStats,
)


client = TestClient(app)


def make_overview(total_orders=2):
    return DeliveryOverview(
        total_orders=total_orders,
        delivered_orders=1,
        sla_evaluated_deliveries=1,
        on_time_deliveries=1,
        late_deliveries=0,
        on_time_rate=100.0,
        average_delivery_time_hours=25.0,
        overdue_orders=0,
        at_risk_orders=0,
        missing_deadline_orders=0,
        excluded_orders=0,
    )


def make_delivery_order(marketplace="OZON"):
    now = datetime.now(timezone.utc)

    return DeliveryOrderSLA(
        order_id="TEST-001",
        marketplace=marketplace,
        fulfillment_type="FBS",
        order_status="DELIVERED",
        sla_status="ON_TIME",
        delivery_deadline=now,
        delivered_at=now,
        delivery_time_hours=25.0,
        delay_hours=None,
        hours_until_deadline=None,
    )


class FakeDeliverySLAService:

    def get_overview(self, marketplace=None):
        if marketplace is not None:
            return make_overview(total_orders=1)

        return make_overview(total_orders=2)

    def get_delivery_orders(self, marketplace=None):
        if marketplace == "WB":
            return [make_delivery_order("WB")]

        if marketplace == "OZON":
            return [make_delivery_order("OZON")]

        return [
            make_delivery_order("OZON"),
            make_delivery_order("WB"),
        ]

    def get_marketplace_stats(self):
        return DeliveryMarketplacesResponse(
            success=True,
            marketplaces=[
                MarketplaceDeliveryStats(
                    marketplace="OZON",
                    total_orders=5,
                    delivered_orders=1,
                    on_time_deliveries=1,
                    late_deliveries=0,
                    on_time_rate=100.0,
                    overdue_orders=2,
                    at_risk_orders=0,
                ),
                MarketplaceDeliveryStats(
                    marketplace="WB",
                    total_orders=5,
                    delivered_orders=1,
                    on_time_deliveries=0,
                    late_deliveries=1,
                    on_time_rate=0.0,
                    overdue_orders=1,
                    at_risk_orders=1,
                ),
            ],
        )


def setup_fake_service(monkeypatch):
    monkeypatch.setattr(
        delivery_api,
        "DeliverySLAService",
        FakeDeliverySLAService,
    )


def test_delivery_overview_returns_200(monkeypatch):
    setup_fake_service(monkeypatch)

    response = client.get("/api/v1/delivery/overview")

    assert response.status_code == 200

    data = response.json()

    assert data["success"] is True
    assert data["overview"]["total_orders"] == 2
    assert data["overview"]["delivered_orders"] == 1
    assert data["overview"]["on_time_rate"] == 100.0


def test_delivery_overview_filters_ozon(monkeypatch):
    setup_fake_service(monkeypatch)

    response = client.get(
        "/api/v1/delivery/overview?marketplace=OZON"
    )

    assert response.status_code == 200
    assert response.json()["overview"]["total_orders"] == 1


def test_delivery_overview_filters_wb(monkeypatch):
    setup_fake_service(monkeypatch)

    response = client.get(
        "/api/v1/delivery/overview?marketplace=WB"
    )

    assert response.status_code == 200
    assert response.json()["overview"]["total_orders"] == 1


def test_delivery_orders_returns_all_marketplaces(monkeypatch):
    setup_fake_service(monkeypatch)

    response = client.get("/api/v1/delivery/orders")

    assert response.status_code == 200

    data = response.json()

    assert data["success"] is True
    assert data["total"] == 2
    assert len(data["orders"]) == 2

    marketplaces = {
        order["marketplace"]
        for order in data["orders"]
    }

    assert marketplaces == {"OZON", "WB"}


def test_delivery_orders_filters_marketplace(monkeypatch):
    setup_fake_service(monkeypatch)

    response = client.get(
        "/api/v1/delivery/orders?marketplace=WB"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 1
    assert data["orders"][0]["marketplace"] == "WB"


def test_delivery_marketplaces_returns_statistics(monkeypatch):
    setup_fake_service(monkeypatch)

    response = client.get(
        "/api/v1/delivery/marketplaces"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["success"] is True
    assert len(data["marketplaces"]) == 2

    assert data["marketplaces"][0]["marketplace"] == "OZON"
    assert data["marketplaces"][1]["marketplace"] == "WB"


def test_invalid_marketplace_returns_422():
    response = client.get(
        "/api/v1/delivery/overview?marketplace=INVALID"
    )

    assert response.status_code == 422


def test_invalid_marketplace_filter_for_orders_returns_422():
    response = client.get(
        "/api/v1/delivery/orders?marketplace=INVALID"
    )

    assert response.status_code == 422
