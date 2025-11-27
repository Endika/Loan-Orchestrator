from abc import ABC, abstractmethod

from app.domain.entities.application import Application


class IApplicationRepository(ABC):
    @abstractmethod
    async def create(self, application: Application) -> Application: ...

    @abstractmethod
    async def get_by_id(self, application_id: int) -> Application | None: ...

    @abstractmethod
    async def get_all(self) -> list[Application]: ...
