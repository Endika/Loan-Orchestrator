from app.domain.entities.run import Run
from app.domain.repositories.application_repository import IApplicationRepository
from app.domain.repositories.pipeline_repository import IPipelineRepository
from app.domain.repositories.run_repository import IRunRepository
from app.domain.services.pipeline_executor import PipelineExecutor


class RunPipelineUseCase:
    def __init__(
        self,
        application_repository: IApplicationRepository,
        pipeline_repository: IPipelineRepository,
        run_repository: IRunRepository,
        pipeline_executor: PipelineExecutor,
    ):
        self.application_repository = application_repository
        self.pipeline_repository = pipeline_repository
        self.run_repository = run_repository
        self.pipeline_executor = pipeline_executor

    async def execute(self, application_id: int, pipeline_id: int) -> Run:
        application = await self.application_repository.get_by_id(application_id)
        if not application:
            raise ValueError(f"Application {application_id} not found")

        pipeline = await self.pipeline_repository.get_by_id(pipeline_id)
        if not pipeline:
            raise ValueError(f"Pipeline {pipeline_id} not found")

        run = await self.pipeline_executor.execute(application, pipeline)

        return await self.run_repository.create(run)
