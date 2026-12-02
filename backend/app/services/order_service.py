
from datetime import datetime
from pathlib import Path

from backend.app.adapters.ozon_adapter import OzonAdapter
from backend.app.adapters.wb_adapter import WBAdapter
from backend.app.schemas.order import Order
from backend.app.services.order_state_repository import OrderStateRepository


ROOT_DIR = Path(__file__).resolve().parents[3]
MOCK_DIR = ROOT_DIR / "mock-data"


class OrderService:

    def __init__(
    self,
    state_repository: OrderStateRepository | None = None,
):
        self.ozon_adapter = OzonAdapter(
            str(MOCK_DIR / "ozon_orders.json")
        )

        self.wb_adapter = WBAdapter(
            str(MOCK_DIR / "wb_orders.json")
        )

        self.state_repository = state_repository or OrderStateRepository()

    def get_all_orders(self) -> list[Order]:
        ozon_orders = self.ozon_adapter.fetch_orders()
        wb_orders = self.wb_adapter.fetch_orders()

        orders = ozon_orders + wb_orders

        updated_orders = []

        for order in orders:
            saved_state = self.state_repository.get_order_state(
                order_id=order.order_id,
                marketplace=order.marketplace,
            )

            if saved_state is not None:
                order = order.model_copy(
                    update={
                        "status": saved_state["status"],
                        "updated_at": datetime.fromisoformat(
                            saved_state["updated_at"]
                        ),
                        "incident": saved_state.get("incident"),
                    }
                )

            updated_orders.append(order)

        return updated_orders
