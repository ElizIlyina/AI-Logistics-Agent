
import pytest

from datetime import datetime, timezone
from pydantic import ValidationError

from backend.app.schemas.inventory import Inventory


def create_inventory(**overrides):
    data = {
        "marketplace": "OZON",
        "sku": "SKU-105",
        "warehouse_id": "MOSCOW-01",
        "quantity": 100,
        "reserved_quantity": 25,
        "safety_stock": 15,
        "updated_at": datetime.now(timezone.utc)
    }

    data.update(overrides)

    return Inventory(**data)


def test_valid_inventory_creation():
    inventory = create_inventory()

    assert inventory.marketplace == "OZON"
    assert inventory.sku == "SKU-105"
    assert inventory.quantity == 100


def test_available_stock_calculation():
    inventory = create_inventory()

    assert inventory.available_stock == 75


def test_zero_stock_is_allowed():
    inventory = create_inventory(
        quantity=0,
        reserved_quantity=0
    )

    assert inventory.available_stock == 0


def test_negative_quantity_is_rejected():
    with pytest.raises(ValidationError):
        create_inventory(quantity=-1)


def test_negative_reserved_quantity_is_rejected():
    with pytest.raises(ValidationError):
        create_inventory(reserved_quantity=-1)


def test_negative_safety_stock_is_rejected():
    with pytest.raises(ValidationError):
        create_inventory(safety_stock=-1)


def test_reserved_quantity_cannot_exceed_quantity():
    with pytest.raises(ValidationError):
        create_inventory(
            quantity=10,
            reserved_quantity=20
        )


def test_timezone_is_required():
    with pytest.raises(ValidationError):
        create_inventory(
            updated_at=datetime(2026, 11, 11, 10, 30)
        )


def test_invalid_marketplace_is_rejected():
    with pytest.raises(ValidationError):
        create_inventory(marketplace="AMAZON")


def test_empty_sku_is_rejected():
    with pytest.raises(ValidationError):
        create_inventory(sku="")


def test_empty_warehouse_id_is_rejected():
    with pytest.raises(ValidationError):
        create_inventory(warehouse_id="")


def test_unknown_field_is_rejected():
    with pytest.raises(ValidationError):
        create_inventory(unknown_field="test")
