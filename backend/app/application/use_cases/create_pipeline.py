from datetime import UTC, datetime

from app.domain.entities.pipeline import Pipeline, PipelineStep, TerminalRule
from app.domain.repositories.pipeline_repository import IPipelineRepository


class CreatePipelineUseCase:
    def __init__(self, repository: IPipelineRepository):
        self.repository = repository

    async def execute(
        self,
        name: str,
        steps: list,
        terminal_rules: list,
    ) -> Pipeline:
        pipeline_steps = [
            PipelineStep(step_type=step["step_type"], params=step.get("params", {}))
            for step in steps
        ]

        pipeline_terminal_rules = [
            TerminalRule(condition=rule["condition"], status=rule["status"])
            for rule in terminal_rules
        ]

        pipeline = Pipeline(
            id=None,
            name=name,
            steps=pipeline_steps,
            terminal_rules=pipeline_terminal_rules,
            created_at=datetime.now(UTC),
        )

        return await self.repository.create(pipeline)
