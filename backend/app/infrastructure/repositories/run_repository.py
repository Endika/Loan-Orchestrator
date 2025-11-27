from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.entities.run import Run, RunStatus, StepLog
from app.domain.repositories.run_repository import IRunRepository
from app.infrastructure.models.run_model import RunModel


class RunRepository(IRunRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, run: Run) -> Run:
        db_run = RunModel(
            application_id=run.application_id,
            pipeline_id=run.pipeline_id,
            status=run.status.value,
            logs=self._logs_to_dict(run.logs),
            completed_at=run.completed_at,
        )

        self.session.add(db_run)
        await self.session.flush()
        await self.session.refresh(db_run)

        return self._to_domain(db_run)

    async def get_by_id(self, run_id: int) -> Run | None:
        result = await self.session.execute(select(RunModel).where(RunModel.id == run_id))
        db_run = result.scalar_one_or_none()

        if not db_run:
            return None

        return self._to_domain(db_run)

    async def get_all(self) -> list[Run]:
        result = await self.session.execute(select(RunModel))
        db_runs = result.scalars().all()

        return [self._to_domain(db_run) for db_run in db_runs]

    async def update(self, run: Run) -> Run:
        result = await self.session.execute(select(RunModel).where(RunModel.id == run.id))
        db_run = result.scalar_one()

        db_run.status = run.status.value
        db_run.logs = self._logs_to_dict(run.logs)
        db_run.completed_at = run.completed_at

        await self.session.flush()
        await self.session.refresh(db_run)

        return self._to_domain(db_run)

    def _to_domain(self, db_model: RunModel) -> Run:
        # db_model.logs is JSON column, mypy doesn't understand it well
        logs_data: list[dict[str, Any]] = db_model.logs if isinstance(db_model.logs, list) else []
        logs = [
            StepLog(
                step_type=str(log.get("step_type", "")),
                status=str(log.get("status", "")),
                output=log.get("output", {}) if isinstance(log.get("output"), dict) else {},
                message=log.get("message"),
            )
            for log in logs_data
        ]

        return Run(
            id=db_model.id,
            application_id=db_model.application_id,
            pipeline_id=db_model.pipeline_id,
            status=RunStatus(db_model.status),
            logs=logs,
            created_at=db_model.created_at,
            completed_at=db_model.completed_at,
        )

    def _logs_to_dict(self, logs: list[StepLog]) -> list[dict]:
        return [
            {
                "step_type": log.step_type,
                "status": log.status,
                "output": log.output,
                "message": log.message,
            }
            for log in logs
        ]
