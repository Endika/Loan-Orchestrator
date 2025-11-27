from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Any


class RunStatus(str, Enum):
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    NEEDS_REVIEW = "NEEDS_REVIEW"
    PENDING = "PENDING"


@dataclass
class StepLog:
    step_type: str
    status: str  # "passed", "failed", "error"
    output: dict[str, Any]
    message: str | None = None


@dataclass
class Run:
    id: int | None
    application_id: int
    pipeline_id: int
    status: RunStatus
    logs: list[StepLog]
    created_at: datetime | None = None
    completed_at: datetime | None = None

    def __post_init__(self):
        if not isinstance(self.logs, list):
            self.logs = []
