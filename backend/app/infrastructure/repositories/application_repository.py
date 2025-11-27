from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import get_logger
from app.domain.entities.application import Application
from app.domain.repositories.application_repository import IApplicationRepository
from app.infrastructure.models.application_model import ApplicationModel


class ApplicationRepository(IApplicationRepository):
    def __init__(self, session: AsyncSession):
        self.session = session
        self.logger = get_logger(__name__)

    async def create(self, application: Application) -> Application:
        self.logger.info(
            "Creating application",
            extra={
                "extra_data": {
                    "applicant_name": application.applicant_name,
                    "amount": application.amount,
                    "country": application.country,
                }
            },
        )

        try:
            db_application = ApplicationModel(
                applicant_name=application.applicant_name,
                amount=application.amount,
                monthly_income=application.monthly_income,
                declared_debts=application.declared_debts,
                country=application.country,
                loan_purpose=application.loan_purpose,
            )

            self.session.add(db_application)
            await self.session.flush()
            await self.session.refresh(db_application)

            self.logger.info(
                "Application created successfully",
                extra={"extra_data": {"application_id": db_application.id}},
            )

            # Datadog metric (commented - uncomment when ready)
            # from app.core.datadog_handler import send_metric_to_datadog
            # from app.core.config import settings
            #
            # if settings.datadog_enabled:
            #     send_metric_to_datadog(
            #         "loan.application.created",
            #         1.0,
            #         metric_type="count",
            #         tags=[
            #             f"country:{application.country}",
            #             f"amount_range:{self._get_amount_range(application.amount)}",
            #         ],
            #     )

            return self._to_domain(db_application)
        except Exception as e:
            self.logger.error(
                "Failed to create application",
                extra={"extra_data": {"error": str(e), "error_type": type(e).__name__}},
                exc_info=True,
            )
            raise

    async def get_by_id(self, application_id: int) -> Application | None:
        result = await self.session.execute(
            select(ApplicationModel).where(ApplicationModel.id == application_id)
        )
        db_application = result.scalar_one_or_none()

        if not db_application:
            return None

        return self._to_domain(db_application)

    async def get_all(self) -> list[Application]:
        result = await self.session.execute(select(ApplicationModel))
        db_applications = result.scalars().all()

        return [self._to_domain(db_app) for db_app in db_applications]

    def _to_domain(self, db_model: ApplicationModel) -> Application:
        # Convert Decimal to float if needed (SQLAlchemy may return Decimal)
        def to_float(value: float | int | object) -> float:
            if isinstance(value, int | float):
                return float(value)
            return float(str(value))

        return Application(
            id=db_model.id,
            applicant_name=db_model.applicant_name,
            amount=to_float(db_model.amount),
            monthly_income=to_float(db_model.monthly_income),
            declared_debts=to_float(db_model.declared_debts),
            country=db_model.country,
            loan_purpose=db_model.loan_purpose,
            created_at=db_model.created_at,
        )
