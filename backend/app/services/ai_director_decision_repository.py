
import json
import threading

from datetime import datetime, timezone
from pathlib import Path

from backend.app.schemas.ai_director_decision import (
    DirectorDecision,
)


class AIDirectorDecisionRepository:
    def __init__(self):
        project_root = Path(__file__).resolve().parents[3]

        self.file_path = (
            project_root
            / "mock-data"
            / "ai_director_decisions.json"
        )

        self.lock = threading.RLock()

        self.file_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        if not self.file_path.exists():
            self._write([])

    def _read(self) -> list[dict]:
        if not self.file_path.exists():
            return []

        try:
            data = json.loads(
                self.file_path.read_text(encoding="utf-8")
            )
        except (json.JSONDecodeError, OSError) as exc:
            raise RuntimeError(
                "Unable to read AI Director decisions"
            ) from exc

        if not isinstance(data, list):
            raise RuntimeError(
                "Invalid AI Director decisions file format"
            )

        return data

    def _write(self, decisions: list[dict]) -> None:
        temp_path = self.file_path.with_suffix(".tmp")

        temp_path.write_text(
            json.dumps(
                decisions,
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )

        temp_path.replace(self.file_path)

    def get_all(self) -> list[DirectorDecision]:
        with self.lock:
            return [
                DirectorDecision.model_validate(item)
                for item in self._read()
            ]

    def get_by_recommendation(
        self,
        recommendation_id: str,
    ) -> DirectorDecision | None:
        with self.lock:
            for item in self._read():
                if item.get("recommendation_id") == recommendation_id:
                    return DirectorDecision.model_validate(item)

        return None

    def create(
        self,
        recommendation_id: str,
        action: str,
        comment: str | None = None,
    ) -> DirectorDecision:
        with self.lock:
            decisions = self._read()

            existing = next(
                (
                    item
                    for item in decisions
                    if item.get("recommendation_id") == recommendation_id
                ),
                None,
            )

            if existing is not None:
                raise ValueError(
                    "A decision already exists for this recommendation"
                )

            decision = DirectorDecision(
                recommendation_id=recommendation_id,
                action=action,
                comment=comment,
                decided_at=datetime.now(timezone.utc),
                decision_mode="HUMAN_APPROVAL",
            )

            decisions.append(
                decision.model_dump(mode="json")
            )

            self._write(decisions)

            return decision
