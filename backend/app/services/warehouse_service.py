
from collections import defaultdict

from backend.app.services.inventory_service import InventoryService
from backend.app.schemas.warehouse import (
    WarehouseItem,
    WarehouseOverview,
)


class WarehouseService:
    def __init__(self, inventory_service=None):
        self.inventory_service = (
            inventory_service or InventoryService()
        )

    def generate_overview(self) -> WarehouseOverview:
        inventory_records = (
            self.inventory_service.get_all_inventory()
        )

        grouped_inventory = defaultdict(list)

        for item in inventory_records:
            key = (item.marketplace, item.warehouse_id)
            grouped_inventory[key].append(item)

        warehouses = []

        for (marketplace, warehouse_id), records in sorted(
            grouped_inventory.items()
        ):
            low_stock_products = sum(
                1
                for item in records
                if item.available_stock < item.safety_stock
            )

            total_products = len(records)

            warehouses.append(
                WarehouseItem(
                    marketplace=marketplace,
                    warehouse_id=warehouse_id,
                    total_products=total_products,
                    physical_stock=sum(
                        item.quantity for item in records
                    ),
                    reserved_stock=sum(
                        item.reserved_quantity for item in records
                    ),
                    available_stock=sum(
                        item.available_stock for item in records
                    ),
                    low_stock_products=low_stock_products,
                    normal_stock_products=(
                        total_products - low_stock_products
                    ),
                )
            )

        return WarehouseOverview(
            total_warehouses=len(warehouses),
            total_products=len(inventory_records),
            physical_stock=sum(
                item.quantity for item in inventory_records
            ),
            reserved_stock=sum(
                item.reserved_quantity for item in inventory_records
            ),
            available_stock=sum(
                item.available_stock for item in inventory_records
            ),
            low_stock_products=sum(
                1
                for item in inventory_records
                if item.available_stock < item.safety_stock
            ),
            warehouses=warehouses,
        )
