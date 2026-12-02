
import json
from pathlib import Path

from backend.app.schemas.sales_history import SalesHistory


class SalesHistoryAdapter:
    def __init__(self, file_path: str | None = None):
        if file_path is None:
            project_root = Path(__file__).resolve().parents[3]
            file_path = project_root / "mock-data" / "sales_history.json"

        self.file_path = Path(file_path)

    def get_all_sales(self) -> list[SalesHistory]:
        if not self.file_path.exists():
            raise FileNotFoundError(
                f"Sales history file not found: {self.file_path}"
            )

        with self.file_path.open("r", encoding="utf-8") as file:
            raw_data = json.load(file)

        if not isinstance(raw_data, list):
            raise ValueError("Sales history must be a JSON list")

        return [
            SalesHistory.model_validate(record)
            for record in raw_data
        ]
