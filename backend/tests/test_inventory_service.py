
import json

import pytest

from backend.app.services.inventory_service import InventoryService
from backend.app.schemas.inventory import Inventory


def write_json(tmp_path, filename, data):
    file_path = tmp_path / filename

    file_path.write_text(
        json.dumps(data),
        encoding="utf-8"
    )

    return str(file_path)


def create_inventory(marketplace, sku, warehouse_id, quantity):
    return {
        "marketplace": marketplace,
        "sku": sku,
        "warehouse_id": warehouse_id,
        "quantity": quantity,
        "reserved_quantity": 0,
        "safety_stock": 10,
        "updated_at": "2026-11-11T08:00:00+00:00"
    }


@pytest.fixture
def inventory_service(tmp_path):
    ozon_data = [
        create_inventory(
            "OZON", "SKU-105", "MOSCOW-01", 100
        ),
        create_inventory(
            "OZON", "SKU-106", "MOSCOW-01", 50
        )
    ]

    wb_data = [
        create_inventory(
            "WB", "SKU-105", "KOLOEDINO-01", 80
        ),
        create_inventory(
            "WB", "SKU-108", "KAZAN-01", 150
        )
    ]

    ozon_path = write_json(
        tmp_path, "ozon.json", ozon_data
    )

    wb_path = write_json(
        tmp_path, "wb.json", wb_data
    )

    return InventoryService(
        ozon_file_path=ozon_path,
        wb_file_path=wb_path
    )


def test_get_all_inventory(inventory_service):
    result = inventory_service.get_all_inventory()

    assert len(result) == 4


def test_get_all_inventory_returns_inventory_objects(
    inventory_service
):
    result = inventory_service.get_all_inventory()

    assert all(
        isinstance(item, Inventory)
        for item in result
    )


def test_get_inventory_by_sku(inventory_service):
    result = inventory_service.get_inventory_by_sku(
        "SKU-105"
    )

    assert len(result) == 2


def test_get_inventory_by_sku_and_marketplace(
    inventory_service
):
    result = inventory_service.get_inventory_by_sku(
        "SKU-105",
        marketplace="OZON"
    )

    assert len(result) == 1
    assert result[0].marketplace == "OZON"
    assert result[0].quantity == 100


def test_get_inventory_by_unknown_sku(inventory_service):
    result = inventory_service.get_inventory_by_sku(
        "UNKNOWN-SKU"
    )

    assert result == []


def test_get_inventory_by_warehouse(inventory_service):
    result = inventory_service.get_inventory_by_warehouse(
        "MOSCOW-01"
    )

    assert len(result) == 2


def test_get_inventory_by_warehouse_and_marketplace(
    inventory_service
):
    result = inventory_service.get_inventory_by_warehouse(
        "MOSCOW-01",
        marketplace="OZON"
    )

    assert len(result) == 2
    assert all(item.marketplace == "OZON" for item in result)


def test_unknown_marketplace_is_rejected(inventory_service):
    with pytest.raises(ValueError, match="Marketplace must be"):
        inventory_service.get_inventory_by_sku(
            "SKU-105",
            marketplace="AMAZON"
        )
