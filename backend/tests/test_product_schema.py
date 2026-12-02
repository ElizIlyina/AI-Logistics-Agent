
import pytest

from pydantic import ValidationError
from decimal import Decimal

from backend.app.schemas.product import Product


def test_valid_product_creation():
    product = Product(
        sku="SKU-105",
        name="Wireless Mouse",
        marketplace="OZON",
        category="Electronics",
        price="49.99"
    )

    assert product.sku == "SKU-105"
    assert product.name == "Wireless Mouse"
    assert product.marketplace == "OZON"
    assert product.price == Decimal("49.99")


def test_invalid_marketplace():
    with pytest.raises(ValidationError):
        Product(
            sku="SKU-105",
            name="Wireless Mouse",
            marketplace="AMAZON",
            price="49.99"
        )


def test_empty_sku_is_rejected():
    with pytest.raises(ValidationError):
        Product(
            sku="",
            name="Wireless Mouse",
            marketplace="OZON",
            price="49.99"
        )


def test_empty_name_is_rejected():
    with pytest.raises(ValidationError):
        Product(
            sku="SKU-105",
            name="",
            marketplace="OZON",
            price="49.99"
        )


def test_negative_price_is_rejected():
    with pytest.raises(ValidationError):
        Product(
            sku="SKU-105",
            name="Wireless Mouse",
            marketplace="OZON",
            price="-10"
        )


def test_unknown_field_is_rejected():
    with pytest.raises(ValidationError):
        Product(
            sku="SKU-105",
            name="Wireless Mouse",
            marketplace="OZON",
            price="49.99",
            unknown_field="test"
        )


def test_optional_fields_have_defaults():
    product = Product(
        sku="SKU-105",
        name="Wireless Mouse",
        marketplace="WB",
        price="49.99"
    )

    assert product.category is None
    assert product.currency == "RUB"
    assert product.is_active is True
