
from decimal import Decimal

import pytest
from pydantic import ValidationError

from backend.app.schemas.order import OrderItem


def test_order_item_valid_data():
    item = OrderItem(
        sku="SKU-105",
        quantity=2,
        unit_price=1500
    )

    assert item.sku == "SKU-105"
    assert item.quantity == 2
    assert item.unit_price == Decimal("1500")


def test_order_item_quantity_must_be_positive():
    with pytest.raises(ValidationError):
        OrderItem(
            sku="SKU-105",
            quantity=0,
            unit_price=1500
        )


def test_order_item_price_cannot_be_negative():
    with pytest.raises(ValidationError):
        OrderItem(
            sku="SKU-105",
            quantity=2,
            unit_price=-100
        )


def test_order_item_sku_cannot_be_empty():
    with pytest.raises(ValidationError):
        OrderItem(
            sku="",
            quantity=2,
            unit_price=1500
        )


def test_order_item_rejects_unknown_fields():
    with pytest.raises(ValidationError):
        OrderItem(
            sku="SKU-105",
            quantity=2,
            unit_price=1500,
            unknown_field="test"
        )
