from dataclasses import dataclass
from datetime import datetime


@dataclass
class Application:
    id: int | None
    applicant_name: str
    amount: float
    monthly_income: float
    declared_debts: float
    country: str
    loan_purpose: str
    created_at: datetime | None = None

    def calculate_dti(self) -> float:
        if self.monthly_income == 0:
            return float("inf")
        return self.declared_debts / self.monthly_income
