
import json

import pytest

from backend.app.adapters.inventory_adapter import InventoryAdapter
from backend.app.schemas.inventory import Inventory


def write_json(tmp_path, data):
    file_path = tmp_path / "inventory.json"

    file_path.write_text(
        json.dumps(data),
        encoding="utf-8"
    )

    return str(file_path)


def valid_inventory():
    return {
        "marketplace": "OZON",
        "sku": "SKU-105",
        "warehouse_id": "MOSCOW-01",
        "quantity": 100,
        "reserved_quantity": 25,
        "safety_stock": 15,
        "updated_at": "2026-11-11T08:00:00+00:00"
    }


def test_adapter_loads_inventory(tmp_path):
    file_path = write_json(
        tmp_path,
        [valid_inventory()]
    )

    adapter = InventoryAdapter(file_path, "OZON")

    result = adapter.fetch_inventory()

    assert len(result) == 1
    assert result[0].sku == "SKU-105"


def test_adapter_returns_inventory_objects(tmp_path):
    file_path = write_json(
        tmp_path,
        [valid_inventory()]
    )

    adapter = InventoryAdapter(file_path, "OZON")

    result = adapter.fetch_inventory()

    assert isinstance(result[0], Inventory)


def test_adapter_loads_empty_list(tmp_path):
    file_path = write_json(tmp_path, [])

    adapter = InventoryAdapter(file_path, "OZON")

    result = adapter.fetch_inventory()

    assert result == []


def test_adapter_rejects_wrong_marketplace(tmp_path):
    data = valid_inventory()
    data["marketplace"] = "WB"

    file_path = write_json(tmp_path, [data])

    adapter = InventoryAdapter(file_path, "OZON")

    with pytest.raises(ValueError, match="Expected marketplace"):
        adapter.fetch_inventory()


def test_adapter_rejects_invalid_inventory(tmp_path):
    data = valid_inventory()
    data["quantity"] = -10

    file_path = write_json(tmp_path, [data])

    adapter = InventoryAdapter(file_path, "OZON")

    with pytest.raises(ValueError):
        adapter.fetch_inventory()


def test_adapter_rejects_non_list_json(tmp_path):
    file_path = write_json(
        tmp_path,
        {"sku": "SKU-105"}
    )

    adapter = InventoryAdapter(file_path, "OZON")

    with pytest.raises(ValueError, match="must contain a list"):
        adapter.fetch_inventory()


def test_adapter_raises_error_when_file_missing(tmp_path):
    file_path = str(tmp_path / "missing.json")

    adapter = InventoryAdapter(file_path, "OZON")

    with pytest.raises(FileNotFoundError):
        adapter.fetch_inventory()


def test_adapter_rejects_invalid_json(tmp_path):
    file_path = tmp_path / "inventory.json"
    file_path.write_text("{invalid json", encoding="utf-8")

    adapter = InventoryAdapter(str(file_path), "OZON")

    with pytest.raises(json.JSONDecodeError):
        adapter.fetch_inventory()
