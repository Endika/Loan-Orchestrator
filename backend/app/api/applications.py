from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.api.dependencies import get_application_repository, get_current_user
from app.application.use_cases.create_application import CreateApplicationUseCase
from app.domain.repositories.application_repository import IApplicationRepository

router = APIRouter()


class ApplicationCreateRequest(BaseModel):
    applicant_name: str
    amount: float
    monthly_income: float
    declared_debts: float
    country: str
    loan_purpose: str


class ApplicationResponse(BaseModel):
    id: int
    applicant_name: str
    amount: float
    monthly_income: float
    declared_debts: float
    country: str
    loan_purpose: str
    created_at: str

    class Config:
        from_attributes = True


@router.post("/applications", response_model=ApplicationResponse)
async def create_application(
    request: ApplicationCreateRequest,
    current_user: dict = Depends(get_current_user),  # noqa: ARG001
    repository: IApplicationRepository = Depends(get_application_repository),
):
    create_use_case = CreateApplicationUseCase(repository=repository)
    application = await create_use_case.execute(
        applicant_name=request.applicant_name,
        amount=request.amount,
        monthly_income=request.monthly_income,
        declared_debts=request.declared_debts,
        country=request.country,
        loan_purpose=request.loan_purpose,
    )

    if application.id is None:
        raise ValueError("Application must have an ID")

    return ApplicationResponse(
        id=application.id,
        applicant_name=application.applicant_name,
        amount=application.amount,
        monthly_income=application.monthly_income,
        declared_debts=application.declared_debts,
        country=application.country,
        loan_purpose=application.loan_purpose,
        created_at=application.created_at.isoformat() if application.created_at else "",
    )


@router.get("/applications", response_model=list[ApplicationResponse])
async def get_applications(
    current_user: dict = Depends(get_current_user),  # noqa: ARG001
    repository: IApplicationRepository = Depends(get_application_repository),
):
    applications = await repository.get_all()

    return [
        ApplicationResponse(
            id=app.id if app.id is not None else 0,  # Fallback, should not happen in practice
            applicant_name=app.applicant_name,
            amount=app.amount,
            monthly_income=app.monthly_income,
            declared_debts=app.declared_debts,
            country=app.country,
            loan_purpose=app.loan_purpose,
            created_at=app.created_at.isoformat() if app.created_at else "",
        )
        for app in applications
        if app.id is not None  # Filter out applications without ID
    ]
