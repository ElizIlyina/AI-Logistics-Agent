
import pytest
from pydantic import ValidationError

from backend.app.schemas.order import Order


def get_valid_order():
    return {
        "order_id": "WB-100245",
        "marketplace": "WB",
        "fulfillment_type": "FBS",
        "status": "IN_DELIVERY",
        "created_at": "2026-11-01T10:00:00Z",
        "updated_at": "2026-11-02T08:00:00Z",
        "delivery_deadline": "2026-11-03T18:00:00Z",
        "warehouse": "Minsk-01",
        "tracking_number": "TR-123456",
        "incident": None
    }


def test_valid_order_creation():
    order = Order(**get_valid_order())

    assert order.order_id == "WB-100245"
    assert order.marketplace == "WB"
    assert order.fulfillment_type == "FBS"


def test_invalid_marketplace():
    data = get_valid_order()
    data["marketplace"] = "AMAZON"

    with pytest.raises(ValidationError):
        Order(**data)


def test_invalid_status():
    data = get_valid_order()
    data["status"] = "UNKNOWN_STATUS"

    with pytest.raises(ValidationError):
        Order(**data)


def test_missing_order_id():
    data = get_valid_order()
    del data["order_id"]

    with pytest.raises(ValidationError):
        Order(**data)


def test_timestamp_without_timezone():
    data = get_valid_order()
    data["created_at"] = "2026-11-01T10:00:00"

    with pytest.raises(ValidationError):
        Order(**data)


def test_unknown_field_is_rejected():
    data = get_valid_order()
    data["unexpected_field"] = "test"

    with pytest.raises(ValidationError):
        Order(**data)


def test_optional_fields_can_be_missing():
    data = get_valid_order()
    del data["tracking_number"]
    del data["warehouse"]

    order = Order(**data)

    assert order.tracking_number is None
    assert order.warehouse is None
