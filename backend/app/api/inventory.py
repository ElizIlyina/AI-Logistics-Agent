
from typing import Literal

from fastapi import APIRouter

from backend.app.services.inventory_service import InventoryService


router = APIRouter()

inventory_service = InventoryService()


@router.get("")
def get_inventory(
    marketplace: Literal["OZON", "WB"] | None = None,
    warehouse_id: str | None = None
):
    inventory = inventory_service.get_all_inventory()

    if marketplace is not None:
        inventory = [
            item for item in inventory
            if item.marketplace == marketplace
        ]

    if warehouse_id is not None:
        inventory = [
            item for item in inventory
            if item.warehouse_id == warehouse_id
        ]

    return {
        "success": True,
        "total": len(inventory),
        "inventory": inventory
    }


@router.get("/{sku}")
def get_inventory_by_sku(
    sku: str,
    marketplace: Literal["OZON", "WB"] | None = None
):
    inventory = inventory_service.get_inventory_by_sku(
        sku=sku,
        marketplace=marketplace
    )

    return {
        "success": True,
        "total": len(inventory),
        "sku": sku,
        "inventory": inventory
    }
