from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.entities.pipeline import Pipeline, PipelineStep, TerminalRule
from app.domain.repositories.pipeline_repository import IPipelineRepository
from app.infrastructure.models.pipeline_model import PipelineModel


class PipelineRepository(IPipelineRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, pipeline: Pipeline) -> Pipeline:
        db_pipeline = PipelineModel(
            name=pipeline.name,
            steps=self._steps_to_dict(pipeline.steps),
            terminal_rules=self._terminal_rules_to_dict(pipeline.terminal_rules),
        )

        self.session.add(db_pipeline)
        await self.session.flush()
        await self.session.refresh(db_pipeline)

        return self._to_domain(db_pipeline)

    async def get_by_id(self, pipeline_id: int) -> Pipeline | None:
        result = await self.session.execute(
            select(PipelineModel).where(PipelineModel.id == pipeline_id)
        )
        db_pipeline = result.scalar_one_or_none()

        if not db_pipeline:
            return None

        return self._to_domain(db_pipeline)

    async def get_all(self) -> list[Pipeline]:
        result = await self.session.execute(select(PipelineModel))
        db_pipelines = result.scalars().all()

        return [self._to_domain(db_pipeline) for db_pipeline in db_pipelines]

    async def update(self, pipeline: Pipeline) -> Pipeline:
        result = await self.session.execute(
            select(PipelineModel).where(PipelineModel.id == pipeline.id)
        )
        db_pipeline = result.scalar_one()

        db_pipeline.name = pipeline.name
        db_pipeline.steps = self._steps_to_dict(pipeline.steps)
        db_pipeline.terminal_rules = self._terminal_rules_to_dict(pipeline.terminal_rules)

        await self.session.flush()
        await self.session.refresh(db_pipeline)

        return self._to_domain(db_pipeline)

    async def delete(self, pipeline_id: int) -> None:
        result = await self.session.execute(
            select(PipelineModel).where(PipelineModel.id == pipeline_id)
        )
        db_pipeline = result.scalar_one_or_none()

        if db_pipeline:
            await self.session.delete(db_pipeline)
            await self.session.flush()

    def _to_domain(self, db_model: PipelineModel) -> Pipeline:
        # db_model.steps and terminal_rules are JSON columns, mypy doesn't understand them well
        steps_data: list[dict[str, Any]] = (
            db_model.steps if isinstance(db_model.steps, list) else []
        )
        steps = [
            PipelineStep(
                step_type=str(step.get("step_type", "")),
                params=step.get("params", {}) if isinstance(step.get("params"), dict) else {},
            )
            for step in steps_data
        ]

        rules_data: list[dict[str, Any]] = (
            db_model.terminal_rules if isinstance(db_model.terminal_rules, list) else []
        )
        terminal_rules = [
            TerminalRule(
                condition=str(rule.get("condition", "")),
                status=str(rule.get("status", "")),
            )
            for rule in rules_data
        ]

        return Pipeline(
            id=db_model.id,
            name=db_model.name,
            steps=steps,
            terminal_rules=terminal_rules,
            created_at=db_model.created_at,
        )

    def _steps_to_dict(self, steps: list[PipelineStep]) -> list[dict]:
        return [{"step_type": step.step_type, "params": step.params} for step in steps]

    def _terminal_rules_to_dict(self, rules: list[TerminalRule]) -> list[dict]:
        return [{"condition": rule.condition, "status": rule.status} for rule in rules]
