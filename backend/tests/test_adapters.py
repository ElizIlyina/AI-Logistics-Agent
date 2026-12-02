
from pathlib import Path

import pytest

from backend.app.adapters.ozon_adapter import OzonAdapter
from backend.app.adapters.wb_adapter import WBAdapter


ROOT_DIR = Path(__file__).resolve().parents[2]
MOCK_DIR = ROOT_DIR / "mock-data"


def test_ozon_adapter_loads_five_orders():
    adapter = OzonAdapter(str(MOCK_DIR / "ozon_orders.json"))

    orders = adapter.fetch_orders()

    assert len(orders) == 5
    assert all(order.marketplace == "OZON" for order in orders)


def test_wb_adapter_loads_five_orders():
    adapter = WBAdapter(str(MOCK_DIR / "wb_orders.json"))

    orders = adapter.fetch_orders()

    assert len(orders) == 5
    assert all(order.marketplace == "WB" for order in orders)


def test_ozon_adapter_returns_order_objects():
    adapter = OzonAdapter(str(MOCK_DIR / "ozon_orders.json"))

    orders = adapter.fetch_orders()

    assert orders[0].order_id == "OZ-1001"
    assert orders[0].fulfillment_type == "FBS"


def test_wb_adapter_returns_order_objects():
    adapter = WBAdapter(str(MOCK_DIR / "wb_orders.json"))

    orders = adapter.fetch_orders()

    assert orders[0].order_id == "WB-2001"
    assert orders[0].fulfillment_type == "FBS"


def test_ozon_adapter_rejects_wrong_marketplace(tmp_path):
    file_path = tmp_path / "wrong_marketplace.json"

    file_path.write_text(
        '{"marketplace": "WB", "orders": []}',
        encoding="utf-8"
    )

    adapter = OzonAdapter(str(file_path))

    with pytest.raises(ValueError):
        adapter.fetch_orders()


def test_wb_adapter_rejects_wrong_marketplace(tmp_path):
    file_path = tmp_path / "wrong_marketplace.json"

    file_path.write_text(
        '{"marketplace": "OZON", "orders": []}',
        encoding="utf-8"
    )

    adapter = WBAdapter(str(file_path))

    with pytest.raises(ValueError):
        adapter.fetch_orders()
