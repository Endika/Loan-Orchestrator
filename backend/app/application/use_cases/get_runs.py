from app.domain.entities.run import Run
from app.domain.repositories.run_repository import IRunRepository


class GetRunsUseCase:
    def __init__(self, repository: IRunRepository):
        self.repository = repository

    async def get_all(self) -> list[Run]:
        return await self.repository.get_all()

    async def get_by_id(self, run_id: int) -> Run | None:
        return await self.repository.get_by_id(run_id)
