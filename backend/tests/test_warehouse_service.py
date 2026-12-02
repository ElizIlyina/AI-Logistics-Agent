
from datetime import datetime, timezone

from backend.app.schemas.inventory import Inventory
from backend.app.services.warehouse_service import WarehouseService


class FakeInventoryService:
    def __init__(self, records):
        self.records = records

    def get_all_inventory(self):
        return self.records


def make_inventory(
    marketplace="OZON",
    sku="SKU-105",
    warehouse_id="MOSCOW-01",
    quantity=100,
    reserved_quantity=20,
    safety_stock=15,
):
    return Inventory(
        marketplace=marketplace,
        sku=sku,
        warehouse_id=warehouse_id,
        quantity=quantity,
        reserved_quantity=reserved_quantity,
        safety_stock=safety_stock,
        updated_at=datetime.now(timezone.utc),
    )


def test_generate_overview_returns_correct_aggregates():
    service = WarehouseService()

    result = service.generate_overview()

    assert result.total_warehouses == 4
    assert result.total_products == 6
    assert result.physical_stock == 597
    assert result.reserved_stock == 128
    assert result.available_stock == 469
    assert result.low_stock_products == 1


def test_same_warehouse_id_in_different_marketplaces_is_separate():
    records = [
        make_inventory(
            marketplace="OZON",
            warehouse_id="CENTRAL-01",
        ),
        make_inventory(
            marketplace="WB",
            warehouse_id="CENTRAL-01",
        ),
    ]

    result = WarehouseService(
        inventory_service=FakeInventoryService(records)
    ).generate_overview()

    assert result.total_warehouses == 2
    assert len(result.warehouses) == 2
    assert {
        (item.marketplace, item.warehouse_id)
        for item in result.warehouses
    } == {
        ("OZON", "CENTRAL-01"),
        ("WB", "CENTRAL-01"),
    }


def test_equal_available_stock_and_safety_stock_is_not_low():
    records = [
        make_inventory(
            quantity=20,
            reserved_quantity=10,
            safety_stock=10,
        )
    ]

    result = WarehouseService(
        inventory_service=FakeInventoryService(records)
    ).generate_overview()

    assert result.low_stock_products == 0
    assert result.warehouses[0].normal_stock_products == 1


def test_available_stock_excludes_reserved_quantity():
    records = [
        make_inventory(
            quantity=100,
            reserved_quantity=70,
            safety_stock=20,
        )
    ]

    result = WarehouseService(
        inventory_service=FakeInventoryService(records)
    ).generate_overview()

    assert result.physical_stock == 100
    assert result.reserved_stock == 70
    assert result.available_stock == 30


def test_empty_inventory_returns_zero_overview():
    result = WarehouseService(
        inventory_service=FakeInventoryService([])
    ).generate_overview()

    assert result.total_warehouses == 0
    assert result.total_products == 0
    assert result.physical_stock == 0
    assert result.reserved_stock == 0
    assert result.available_stock == 0
    assert result.low_stock_products == 0
    assert result.warehouses == []


def test_all_products_have_normal_stock():
    records = [
        make_inventory(sku="SKU-101", quantity=100, reserved_quantity=10, safety_stock=20),
        make_inventory(sku="SKU-102", quantity=80, reserved_quantity=10, safety_stock=15),
    ]

    result = WarehouseService(
        inventory_service=FakeInventoryService(records)
    ).generate_overview()

    assert result.low_stock_products == 0
    assert result.warehouses[0].normal_stock_products == 2


def test_all_products_have_low_stock():
    records = [
        make_inventory(sku="SKU-101", quantity=10, reserved_quantity=5, safety_stock=10),
        make_inventory(sku="SKU-102", quantity=8, reserved_quantity=4, safety_stock=8),
    ]

    result = WarehouseService(
        inventory_service=FakeInventoryService(records)
    ).generate_overview()

    assert result.low_stock_products == 2
    assert result.warehouses[0].low_stock_products == 2
    assert result.warehouses[0].normal_stock_products == 0


def test_zero_quantity_is_counted_as_low_stock():
    records = [
        make_inventory(
            quantity=0,
            reserved_quantity=0,
            safety_stock=5,
        )
    ]

    result = WarehouseService(
        inventory_service=FakeInventoryService(records)
    ).generate_overview()

    assert result.available_stock == 0
    assert result.low_stock_products == 1


def test_warehouse_totals_are_consistent():
    records = [
        make_inventory(
            sku="SKU-101",
            quantity=100,
            reserved_quantity=20,
            safety_stock=15,
        ),
        make_inventory(
            sku="SKU-102",
            quantity=50,
            reserved_quantity=10,
            safety_stock=10,
        ),
    ]

    result = WarehouseService(
        inventory_service=FakeInventoryService(records)
    ).generate_overview()

    warehouse = result.warehouses[0]

    assert warehouse.total_products == 2
    assert warehouse.physical_stock == 150
    assert warehouse.reserved_stock == 30
    assert warehouse.available_stock == 120
    assert warehouse.physical_stock - warehouse.reserved_stock == warehouse.available_stock


def test_multiple_skus_in_same_warehouse_are_grouped():
    records = [
        make_inventory(sku="SKU-101", warehouse_id="MOSCOW-01"),
        make_inventory(sku="SKU-102", warehouse_id="MOSCOW-01"),
        make_inventory(sku="SKU-103", warehouse_id="MOSCOW-01"),
    ]

    result = WarehouseService(
        inventory_service=FakeInventoryService(records)
    ).generate_overview()

    assert result.total_warehouses == 1
    assert result.total_products == 3
    assert result.warehouses[0].total_products == 3


def test_warehouses_are_returned_in_deterministic_order():
    records = [
        make_inventory(marketplace="WB", warehouse_id="Z-KAZAN"),
        make_inventory(marketplace="OZON", warehouse_id="SPB"),
        make_inventory(marketplace="OZON", warehouse_id="MOSCOW"),
    ]

    result = WarehouseService(
        inventory_service=FakeInventoryService(records)
    ).generate_overview()

    actual_order = [
        (item.marketplace, item.warehouse_id)
        for item in result.warehouses
    ]

    assert actual_order == [
        ("OZON", "MOSCOW"),
        ("OZON", "SPB"),
        ("WB", "Z-KAZAN"),
    ]


def test_global_totals_match_sum_of_warehouse_totals():
    result = WarehouseService().generate_overview()

    assert result.total_products == sum(
        item.total_products for item in result.warehouses
    )
    assert result.physical_stock == sum(
        item.physical_stock for item in result.warehouses
    )
    assert result.reserved_stock == sum(
        item.reserved_stock for item in result.warehouses
    )
    assert result.available_stock == sum(
        item.available_stock for item in result.warehouses
    )
    assert result.low_stock_products == sum(
        item.low_stock_products for item in result.warehouses
    )
