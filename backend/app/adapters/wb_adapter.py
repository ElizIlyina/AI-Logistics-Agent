
import json
from pathlib import Path

from backend.app.schemas.order import Order


class WBAdapter:

    def __init__(self, file_path: str):
        self.file_path = Path(file_path)

    def fetch_orders(self) -> list[Order]:
        with self.file_path.open("r", encoding="utf-8") as file:
            data = json.load(file)

        if data.get("marketplace") != "WB":
            raise ValueError("Invalid marketplace in WB data")

        orders = []

        for item in data["orders"]:
            order_data = {
                **item,
                "marketplace": "WB"
            }

            order = Order(**order_data)
            orders.append(order)

        return orders
