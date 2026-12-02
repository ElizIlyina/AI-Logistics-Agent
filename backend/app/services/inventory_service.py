
from pathlib import Path

from backend.app.adapters.inventory_adapter import InventoryAdapter
from backend.app.schemas.inventory import Inventory


ROOT_DIR = Path(__file__).resolve().parents[3]
MOCK_DIR = ROOT_DIR / "mock-data"


class InventoryService:
    """
    Combines inventory data from Ozon and Wildberries.
    """

    def __init__(
        self,
        ozon_file_path: str | None = None,
        wb_file_path: str | None = None
    ):
        self.ozon_adapter = InventoryAdapter(
            ozon_file_path or str(MOCK_DIR / "ozon_inventory.json"),
            "OZON"
        )

        self.wb_adapter = InventoryAdapter(
            wb_file_path or str(MOCK_DIR / "wb_inventory.json"),
            "WB"
        )

    def get_all_inventory(self) -> list[Inventory]:
        ozon_inventory = self.ozon_adapter.fetch_inventory()
        wb_inventory = self.wb_adapter.fetch_inventory()

        return ozon_inventory + wb_inventory

    def get_inventory_by_sku(
        self,
        sku: str,
        marketplace: str | None = None
    ) -> list[Inventory]:

        self._validate_marketplace(marketplace)

        inventory = self.get_all_inventory()

        return [
            item for item in inventory
            if item.sku == sku
            and (
                marketplace is None
                or item.marketplace == marketplace
            )
        ]

    def get_inventory_by_warehouse(
        self,
        warehouse_id: str,
        marketplace: str | None = None
    ) -> list[Inventory]:

        self._validate_marketplace(marketplace)

        inventory = self.get_all_inventory()

        return [
            item for item in inventory
            if item.warehouse_id == warehouse_id
            and (
                marketplace is None
                or item.marketplace == marketplace
            )
        ]

    @staticmethod
    def _validate_marketplace(marketplace: str | None):
        if marketplace is not None and marketplace not in ("OZON", "WB"):
            raise ValueError(
                "Marketplace must be OZON or WB"
            )
