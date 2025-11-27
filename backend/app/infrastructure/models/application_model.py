from sqlalchemy import Column, DateTime, Float, Integer, String
from sqlalchemy.sql import func

from app.infrastructure.database.base import Base


class ApplicationModel(Base):
    __tablename__ = "applications"

    id = Column(Integer, primary_key=True, index=True)
    applicant_name = Column(String, nullable=False)
    amount = Column(Float, nullable=False)
    monthly_income = Column(Float, nullable=False)
    declared_debts = Column(Float, nullable=False)
    country = Column(String, nullable=False)
    loan_purpose = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
