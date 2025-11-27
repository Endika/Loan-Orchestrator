from abc import ABC, abstractmethod
from typing import Any

from app.core.config import settings
from app.domain.entities.application import Application


class IStepExecutor(ABC):
    @abstractmethod
    async def execute(self, application: Application, params: dict[str, Any]) -> dict[str, Any]:
        pass


class DTIRuleExecutor(IStepExecutor):
    async def execute(self, application: Application, params: dict[str, Any]) -> dict[str, Any]:
        max_dti = params.get("max_dti", 0.40)
        dti = application.calculate_dti()

        passed = dti < max_dti

        return {
            "status": "passed" if passed else "failed",
            "output": {
                "dti": dti,
                "max_dti": max_dti,
                "passed": passed,
            },
            "message": (
                f"DTI {dti:.2%} is below threshold {max_dti:.2%}"
                if passed
                else f"DTI {dti:.2%} exceeds threshold {max_dti:.2%}"
            ),
        }


class AmountPolicyExecutor(IStepExecutor):
    async def execute(self, application: Application, params: dict[str, Any]) -> dict[str, Any]:
        caps = params.get("caps", settings.default_amount_caps)
        cap = caps.get(
            application.country, caps.get("OTHER", settings.default_amount_caps.get("OTHER", 20000))
        )

        passed = application.amount <= cap

        return {
            "status": "passed" if passed else "failed",
            "output": {
                "amount": application.amount,
                "cap": cap,
                "country": application.country,
                "passed": passed,
            },
            "message": (
                f"Amount {application.amount} is within limit {cap} for {application.country}"
                if passed
                else f"Amount {application.amount} exceeds limit {cap} for {application.country}"
            ),
        }


class RiskScoringExecutor(IStepExecutor):
    async def execute(self, application: Application, params: dict[str, Any]) -> dict[str, Any]:
        approve_threshold = params.get("approve_threshold", 45)
        dti = application.calculate_dti()

        max_allowed = settings.default_amount_caps.get(
            application.country, settings.default_amount_caps.get("OTHER", 20000)
        )

        risk = (dti * 100) + ((application.amount / max_allowed) * 20)

        return {
            "status": "passed" if risk <= approve_threshold else "failed",
            "output": {
                "risk": risk,
                "approve_threshold": approve_threshold,
                "dti": dti,
                "amount_ratio": application.amount / max_allowed,
            },
            "message": (
                f"Risk score {risk:.2f} is within threshold {approve_threshold}"
                if risk <= approve_threshold
                else f"Risk score {risk:.2f} exceeds threshold {approve_threshold}"
            ),
        }


class SentimentCheckExecutor(IStepExecutor):
    def __init__(self, openai_service: Any | None = None):
        self.openai_service = openai_service

    async def execute(self, application: Application, params: dict[str, Any]) -> dict[str, Any]:
        if not self.openai_service:
            risky_keywords = params.get("risky_keywords", ["gambling", "crypto", "speculation"])
            loan_purpose_lower = application.loan_purpose.lower()
            found_keywords = [kw for kw in risky_keywords if kw.lower() in loan_purpose_lower]

            if found_keywords:
                return {
                    "status": "failed",
                    "output": {
                        "found_keywords": found_keywords,
                        "loan_purpose": application.loan_purpose,
                    },
                    "message": f"Risky keywords detected: {', '.join(found_keywords)}",
                }

            return {
                "status": "passed",
                "output": {
                    "loan_purpose": application.loan_purpose,
                    "found_keywords": [],
                },
                "message": "No risky keywords detected",
            }

        result = await self.openai_service.analyze_sentiment(application.loan_purpose)
        return result  # type: ignore[no-any-return]
