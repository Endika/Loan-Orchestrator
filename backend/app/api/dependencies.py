from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.repositories.application_repository import IApplicationRepository
from app.domain.repositories.pipeline_repository import IPipelineRepository
from app.domain.repositories.run_repository import IRunRepository
from app.infrastructure.database import get_db_session
from app.infrastructure.repositories.application_repository import ApplicationRepository
from app.infrastructure.repositories.pipeline_repository import PipelineRepository
from app.infrastructure.repositories.run_repository import RunRepository
from app.infrastructure.services.auth_service import AuthService

security = HTTPBearer()


async def get_application_repository(
    session: AsyncSession = Depends(get_db_session),
) -> IApplicationRepository:
    return ApplicationRepository(session=session)


async def get_pipeline_repository(
    session: AsyncSession = Depends(get_db_session),
) -> IPipelineRepository:
    return PipelineRepository(session=session)


async def get_run_repository(
    session: AsyncSession = Depends(get_db_session),
) -> IRunRepository:
    return RunRepository(session=session)


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
) -> dict:
    token = credentials.credentials
    payload = AuthService.verify_token(token)
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return payload
