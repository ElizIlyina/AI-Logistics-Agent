
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

import pytest

from backend.app.services.delivery_sla_service import DeliverySLAService


UTC = timezone.utc
NOW = datetime(2026, 11, 14, 10, 0, tzinfo=UTC)


def make_order(
    order_id="TEST-001",
    marketplace="OZON",
    status="IN_DELIVERY",
    created_at=None,
    updated_at=None,
    deadline=None,
    fulfillment_type="FBS",
):
    return SimpleNamespace(
        order_id=order_id,
        marketplace=marketplace,
        fulfillment_type=fulfillment_type,
        status=status,
        created_at=created_at or NOW - timedelta(days=2),
        updated_at=updated_at or NOW - timedelta(hours=1),
        delivery_deadline=deadline,
    )


def make_service(orders):
    fake_order_service = SimpleNamespace(
        get_all_orders=lambda: orders
    )
    return DeliverySLAService(order_service=fake_order_service)


@pytest.mark.parametrize(
    "status,deadline,updated_at,expected",
    [
        (
            "DELIVERED",
            NOW,
            NOW,
            "ON_TIME",
        ),
        (
            "DELIVERED",
            NOW - timedelta(hours=1),
            NOW,
            "LATE",
        ),
        (
            "IN_DELIVERY",
            NOW - timedelta(hours=1),
            NOW,
            "OVERDUE",
        ),
        (
            "IN_DELIVERY",
            NOW + timedelta(hours=24),
            NOW,
            "AT_RISK",
        ),
        (
            "IN_DELIVERY",
            NOW,
            NOW,
            "AT_RISK",
        ),
        (
            "IN_DELIVERY",
            NOW + timedelta(hours=24, seconds=1),
            NOW,
            "ON_TRACK",
        ),
        (
            "CANCELLED",
            NOW - timedelta(hours=1),
            NOW,
            "EXCLUDED",
        ),
        (
            "IN_DELIVERY",
            None,
            NOW,
            "MISSING_DEADLINE",
        ),
    ],
)
def test_delivery_sla_status_classification(
    status,
    deadline,
    updated_at,
    expected,
):
    order = make_order(
        status=status,
        deadline=deadline,
        updated_at=updated_at,
    )

    result = make_service([order]).get_delivery_orders(now=NOW)

    assert len(result) == 1
    assert result[0].sla_status == expected


def test_late_delivery_delay_is_calculated_correctly():
    deadline = NOW - timedelta(hours=5)
    delivered_at = NOW - timedelta(hours=2)

    order = make_order(
        status="DELIVERED",
        deadline=deadline,
        updated_at=delivered_at,
    )

    result = make_service([order]).get_delivery_orders(now=NOW)

    assert result[0].sla_status == "LATE"
    assert result[0].delay_hours == 3


def test_overdue_delay_is_calculated_from_current_time():
    deadline = NOW - timedelta(hours=8)

    order = make_order(
        status="IN_DELIVERY",
        deadline=deadline,
    )

    result = make_service([order]).get_delivery_orders(now=NOW)

    assert result[0].sla_status == "OVERDUE"
    assert result[0].delay_hours == 8
    assert result[0].hours_until_deadline == -8


def test_delivery_time_is_calculated_correctly():
    created_at = NOW - timedelta(hours=50)
    delivered_at = NOW - timedelta(hours=10)

    order = make_order(
        status="DELIVERED",
        created_at=created_at,
        updated_at=delivered_at,
        deadline=NOW,
    )

    result = make_service([order]).get_delivery_orders(now=NOW)

    assert result[0].delivery_time_hours == 40


def test_marketplace_filter_is_case_insensitive():
    orders = [
        make_order(order_id="OZ-1", marketplace="OZON", deadline=NOW),
        make_order(order_id="WB-1", marketplace="WB", deadline=NOW),
    ]

    result = make_service(orders).get_delivery_orders(
        marketplace="ozon",
        now=NOW,
    )

    assert len(result) == 1
    assert result[0].marketplace == "OZON"


def test_invalid_marketplace_is_rejected():
    service = make_service([])

    with pytest.raises(ValueError, match="Marketplace must be OZON or WB"):
        service.get_delivery_orders(
            marketplace="AMAZON",
            now=NOW,
        )


def test_naive_current_time_is_rejected():
    service = make_service([])
    naive_now = datetime(2026, 11, 14, 10, 0)

    with pytest.raises(
        ValueError,
        match="Current time must include timezone information",
    ):
        service.get_delivery_orders(now=naive_now)


def test_empty_orders_return_zero_metrics():
    overview = make_service([]).get_overview(now=NOW)

    assert overview.total_orders == 0
    assert overview.delivered_orders == 0
    assert overview.on_time_rate == 0
    assert overview.average_delivery_time_hours is None
    assert overview.sla_evaluated_deliveries == 0


def test_overview_calculates_all_metrics():
    orders = [
        make_order(
            order_id="1",
            status="DELIVERED",
            created_at=NOW - timedelta(hours=30),
            updated_at=NOW - timedelta(hours=5),
            deadline=NOW,
        ),
       make_order(
           order_id="2",
           status="DELIVERED",
          created_at=NOW - timedelta(hours=50),
          updated_at=NOW,
          deadline=NOW - timedelta(hours=5),
      ),
        make_order(
            order_id="3",
            status="IN_DELIVERY",
            deadline=NOW - timedelta(hours=4),
        ),
        make_order(
            order_id="4",
            status="IN_DELIVERY",
            deadline=NOW + timedelta(hours=12),
        ),
        make_order(
            order_id="5",
            status="IN_DELIVERY",
            deadline=None,
        ),
        make_order(
            order_id="6",
            status="CANCELLED",
            deadline=NOW,
        ),
    ]

    overview = make_service(orders).get_overview(now=NOW)

    assert overview.total_orders == 6
    assert overview.delivered_orders == 2
    assert overview.sla_evaluated_deliveries == 2
    assert overview.on_time_deliveries == 1
    assert overview.late_deliveries == 1
    assert overview.on_time_rate == 50
    assert overview.average_delivery_time_hours == 37.5    
    assert overview.overdue_orders == 1
    assert overview.at_risk_orders == 1
    assert overview.missing_deadline_orders == 1
    assert overview.excluded_orders == 1


def test_marketplace_statistics_are_separated():
    orders = [
        make_order(
            order_id="OZ-1",
            marketplace="OZON",
            status="DELIVERED",
            deadline=NOW,
            updated_at=NOW,
        ),
        make_order(
            order_id="WB-1",
            marketplace="WB",
            status="DELIVERED",
            deadline=NOW - timedelta(hours=1),
            updated_at=NOW,
        ),
    ]

    result = make_service(orders).get_marketplace_stats(now=NOW)

    assert result.success is True
    assert len(result.marketplaces) == 2

    ozon = next(x for x in result.marketplaces if x.marketplace == "OZON")
    wb = next(x for x in result.marketplaces if x.marketplace == "WB")

    assert ozon.on_time_rate == 100
    assert wb.on_time_rate == 0
    assert ozon.delivered_orders == 1
    assert wb.delivered_orders == 1


def test_different_timezone_offsets_are_compared_correctly():
    deadline = datetime(
        2026, 11, 14, 12, 0,
        tzinfo=timezone(timedelta(hours=2)),
    )
    delivered_at = datetime(
        2026, 11, 14, 10, 30,
        tzinfo=UTC,
    )

    order = make_order(
        status="DELIVERED",
        deadline=deadline,
        updated_at=delivered_at,
    )

    result = make_service([order]).get_delivery_orders(now=NOW)

    assert result[0].sla_status == "LATE"
    assert result[0].delay_hours == 0.5


def test_delivery_duration_cannot_be_negative():
    order = make_order(
        status="DELIVERED",
        created_at=NOW,
        updated_at=NOW - timedelta(hours=1),
        deadline=NOW,
    )

    result = make_service([order]).get_delivery_orders(now=NOW)

    assert result[0].delivery_time_hours == 0
