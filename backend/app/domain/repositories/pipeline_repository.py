from abc import ABC, abstractmethod

from app.domain.entities.pipeline import Pipeline


class IPipelineRepository(ABC):
    @abstractmethod
    async def create(self, pipeline: Pipeline) -> Pipeline: ...

    @abstractmethod
    async def get_by_id(self, pipeline_id: int) -> Pipeline | None: ...

    @abstractmethod
    async def get_all(self) -> list[Pipeline]: ...

    @abstractmethod
    async def update(self, pipeline: Pipeline) -> Pipeline: ...
    @abstractmethod
    async def delete(self, pipeline_id: int) -> None: ...
