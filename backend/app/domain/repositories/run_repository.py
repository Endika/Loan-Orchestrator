from abc import ABC, abstractmethod

from app.domain.entities.run import Run


class IRunRepository(ABC):
    @abstractmethod
    async def create(self, run: Run) -> Run: ...

    @abstractmethod
    async def get_by_id(self, run_id: int) -> Run | None: ...

    @abstractmethod
    async def get_all(self) -> list[Run]: ...

    @abstractmethod
    async def update(self, run: Run) -> Run: ...
