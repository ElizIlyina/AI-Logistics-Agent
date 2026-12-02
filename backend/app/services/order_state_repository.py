
import json
import threading

from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[3]
STATE_FILE = PROJECT_ROOT / "mock-data" / "order_lifecycle_state.json"


class OrderStateRepository:
    """
    Persistent storage for order status overrides and status history.
    Original marketplace mock files are never modified.
    """

    _lock = threading.RLock()

    def __init__(self, file_path: str | None = None):
        self.file_path = Path(file_path) if file_path else STATE_FILE

    def _empty_state(self) -> dict:
        return {
            "orders": {},
            "history": [],
        }

    def _read_state(self) -> dict:
        if not self.file_path.exists():
            return self._empty_state()

        try:
            with self.file_path.open("r", encoding="utf-8") as file:
                state = json.load(file)
        except (json.JSONDecodeError, OSError) as exc:
            raise RuntimeError(
                f"Could not read order state file: {self.file_path}"
            ) from exc

        if (
            not isinstance(state, dict)
            or not isinstance(state.get("orders"), dict)
            or not isinstance(state.get("history"), list)
        ):
            raise RuntimeError("Order state file has an invalid structure")

        return state

    def _write_state(self, state: dict) -> None:
        self.file_path.parent.mkdir(parents=True, exist_ok=True)

        temporary_file = self.file_path.with_suffix(".tmp")

        try:
            with temporary_file.open("w", encoding="utf-8") as file:
                json.dump(
                    state,
                    file,
                    ensure_ascii=False,
                    indent=2,
                )
                file.flush()

            temporary_file.replace(self.file_path)

        except OSError as exc:
            if temporary_file.exists():
                temporary_file.unlink()

            raise RuntimeError(
                f"Could not save order state file: {self.file_path}"
            ) from exc

    @staticmethod
    def make_order_key(order_id: str, marketplace: str) -> str:
        return f"{marketplace}:{order_id}"

    def get_order_state(
        self,
        order_id: str,
        marketplace: str,
    ) -> dict | None:
        key = self.make_order_key(order_id, marketplace)

        with self._lock:
            state = self._read_state()
            return state["orders"].get(key)

    def save_transition(
        self,
        order_id: str,
        marketplace: str,
        previous_status: str,
        new_status: str,
        changed_at: str,
        reason: str | None = None,
    ) -> None:
        key = self.make_order_key(order_id, marketplace)

        with self._lock:
            state = self._read_state()

            previous_state = state["orders"].get(key, {})

            order_state = {
                "status": new_status,
                "updated_at": changed_at,
                "incident": previous_state.get("incident"),
            }

            if new_status == "CANCELLED":
                order_state["incident"] = reason

            state["orders"][key] = order_state

            state["history"].append({
                "order_id": order_id,
                "marketplace": marketplace,
                "previous_status": previous_status,
                "new_status": new_status,
                "changed_at": changed_at,
                "reason": reason,
            })

            self._write_state(state)

    def get_order_history(
        self,
        order_id: str,
        marketplace: str | None = None,
    ) -> list[dict]:
        with self._lock:
            state = self._read_state()

        history = [
            item
            for item in state["history"]
            if item["order_id"] == order_id
        ]

        if marketplace is not None:
            history = [
                item
                for item in history
                if item["marketplace"] == marketplace
            ]

        return history
