from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.api.dependencies import (
    get_application_repository,
    get_pipeline_repository,
    get_run_repository,
)
from app.application.use_cases.get_runs import GetRunsUseCase
from app.application.use_cases.run_pipeline import RunPipelineUseCase
from app.core.config import settings
from app.core.container import Container
from app.domain.repositories.application_repository import IApplicationRepository
from app.domain.repositories.pipeline_repository import IPipelineRepository
from app.domain.repositories.run_repository import IRunRepository

router = APIRouter()


class RunRequest(BaseModel):
    application_id: int
    pipeline_id: int


class StepLogResponse(BaseModel):
    step_type: str
    status: str
    output: dict
    message: str | None = None


class RunResponse(BaseModel):
    id: int
    application_id: int
    pipeline_id: int
    status: str
    logs: list[StepLogResponse]
    created_at: str
    completed_at: str | None = None

    class Config:
        from_attributes = True


@router.post("/runs", response_model=RunResponse)
async def run_pipeline(
    request: RunRequest,
    application_repository: IApplicationRepository = Depends(get_application_repository),
    pipeline_repository: IPipelineRepository = Depends(get_pipeline_repository),
    run_repository: IRunRepository = Depends(get_run_repository),
):
    container = Container()
    container.config.database_url.from_value(settings.database_url)
    container.config.openai_api_key.from_value(settings.openai_api_key)

    pipeline_executor = container.pipeline_executor()
    run_use_case = RunPipelineUseCase(
        application_repository=application_repository,
        pipeline_repository=pipeline_repository,
        run_repository=run_repository,
        pipeline_executor=pipeline_executor,
    )

    try:
        run = await run_use_case.execute(
            application_id=request.application_id,
            pipeline_id=request.pipeline_id,
        )

        if run.id is None:
            raise ValueError("Run must have an ID")

        return RunResponse(
            id=run.id,
            application_id=run.application_id,
            pipeline_id=run.pipeline_id,
            status=run.status.value,
            logs=[
                StepLogResponse(
                    step_type=log.step_type,
                    status=log.status,
                    output=log.output,
                    message=log.message,
                )
                for log in run.logs
            ],
            created_at=run.created_at.isoformat() if run.created_at else "",
            completed_at=run.completed_at.isoformat() if run.completed_at else None,
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e)) from e


@router.get("/runs", response_model=list[RunResponse])
async def get_runs(
    run_repository: IRunRepository = Depends(get_run_repository),
):
    get_runs_use_case = GetRunsUseCase(repository=run_repository)
    runs = await get_runs_use_case.get_all()

    return [
        RunResponse(
            id=run.id if run.id is not None else 0,  # Fallback, should not happen
            application_id=run.application_id,
            pipeline_id=run.pipeline_id,
            status=run.status.value,
            logs=[
                StepLogResponse(
                    step_type=log.step_type,
                    status=log.status,
                    output=log.output,
                    message=log.message,
                )
                for log in run.logs
            ],
            created_at=run.created_at.isoformat() if run.created_at else "",
            completed_at=run.completed_at.isoformat() if run.completed_at else None,
        )
        for run in runs
        if run.id is not None  # Filter out runs without ID
    ]


@router.get("/runs/{run_id}", response_model=RunResponse)
async def get_run(
    run_id: int,
    run_repository: IRunRepository = Depends(get_run_repository),
):
    get_runs_use_case = GetRunsUseCase(repository=run_repository)
    run = await get_runs_use_case.get_by_id(run_id)

    if not run:
        raise HTTPException(status_code=404, detail="Run not found")

    if run.id is None:
        raise ValueError("Run must have an ID")

    return RunResponse(
        id=run.id,
        application_id=run.application_id,
        pipeline_id=run.pipeline_id,
        status=run.status.value,
        logs=[
            StepLogResponse(
                step_type=log.step_type,
                status=log.status,
                output=log.output,
                message=log.message,
            )
            for log in run.logs
        ],
        created_at=run.created_at.isoformat() if run.created_at else "",
        completed_at=run.completed_at.isoformat() if run.completed_at else None,
    )
