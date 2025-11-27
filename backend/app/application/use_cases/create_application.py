from datetime import UTC, datetime

from app.domain.entities.application import Application
from app.domain.repositories.application_repository import IApplicationRepository


class CreateApplicationUseCase:
    def __init__(self, repository: IApplicationRepository):
        self.repository = repository

    async def execute(
        self,
        applicant_name: str,
        amount: float,
        monthly_income: float,
        declared_debts: float,
        country: str,
        loan_purpose: str,
    ) -> Application:
        application = Application(
            id=None,
            applicant_name=applicant_name,
            amount=amount,
            monthly_income=monthly_income,
            declared_debts=declared_debts,
            country=country,
            loan_purpose=loan_purpose,
            created_at=datetime.now(UTC),
        )

        return await self.repository.create(application)
