from dataclasses import dataclass
from datetime import datetime
from typing import Any


@dataclass
class PipelineStep:
    step_type: str
    params: dict[str, Any]


@dataclass
class TerminalRule:
    condition: str
    status: str


@dataclass
class Pipeline:
    id: int | None
    name: str
    steps: list[PipelineStep]
    terminal_rules: list[TerminalRule]
    created_at: datetime | None = None

    def __post_init__(self):
        if not isinstance(self.steps, list):
            raise ValueError("steps must be a list")
        if not isinstance(self.terminal_rules, list):
            raise ValueError("terminal_rules must be a list")
