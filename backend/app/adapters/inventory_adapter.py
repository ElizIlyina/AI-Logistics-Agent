
import json
from pathlib import Path

from backend.app.schemas.inventory import Inventory


class InventoryAdapter:
    """
    Loads inventory data from a mock JSON file
    and converts it into Inventory objects.
    """

    def __init__(self, file_path: str, marketplace: str):
        self.file_path = Path(file_path)
        self.marketplace = marketplace

    def fetch_inventory(self) -> list[Inventory]:

        if not self.file_path.exists():
            raise FileNotFoundError(
                f"Inventory file not found: {self.file_path}"
            )

        with self.file_path.open(
            "r",
            encoding="utf-8"
        ) as file:
            raw_data = json.load(file)

        if not isinstance(raw_data, list):
            raise ValueError(
                "Inventory JSON must contain a list"
            )

        inventory_records = []

        for item in raw_data:
            inventory = Inventory.model_validate(item)

            if inventory.marketplace != self.marketplace:
                raise ValueError(
                    f"Expected marketplace {self.marketplace}, "
                    f"got {inventory.marketplace}"
                )

            inventory_records.append(inventory)

        return inventory_records
