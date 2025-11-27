import pytest

from app.domain.entities.application import Application
from app.domain.services.step_executors import (
    AmountPolicyExecutor,
    DTIRuleExecutor,
    RiskScoringExecutor,
    SentimentCheckExecutor,
)


class TestDTIRuleExecutor:
    @pytest.mark.asyncio
    async def test_dti_rule_passes(self, sample_application):
        executor = DTIRuleExecutor()
        result = await executor.execute(sample_application, {"max_dti": 0.40})

        assert result["status"] == "passed"
        assert result["output"]["dti"] == 0.125  # 500/4000
        assert result["output"]["max_dti"] == 0.40
        assert result["output"]["passed"] is True

    @pytest.mark.asyncio
    async def test_dti_rule_fails(self, sample_application_high_dti):
        executor = DTIRuleExecutor()
        result = await executor.execute(sample_application_high_dti, {"max_dti": 0.40})

        assert result["status"] == "failed"
        assert result["output"]["dti"] == 0.60  # 1200/2000
        assert result["output"]["passed"] is False

    @pytest.mark.asyncio
    async def test_dti_rule_default_threshold(self, sample_application):
        executor = DTIRuleExecutor()
        result = await executor.execute(sample_application, {})

        assert result["status"] == "passed"
        assert result["output"]["max_dti"] == 0.40  # Default


class TestAmountPolicyExecutor:
    @pytest.mark.asyncio
    async def test_amount_policy_passes_within_limit(self, sample_application):
        executor = AmountPolicyExecutor()
        result = await executor.execute(
            sample_application,
            {"caps": {"ES": 30000, "FR": 25000, "DE": 35000, "OTHER": 20000}},
        )

        assert result["status"] == "passed"
        assert result["output"]["amount"] == 12000.0
        assert result["output"]["cap"] == 30000
        assert result["output"]["country"] == "ES"

    @pytest.mark.asyncio
    async def test_amount_policy_fails_exceeds_limit(self, sample_application_high_dti):
        executor = AmountPolicyExecutor()
        result = await executor.execute(
            sample_application_high_dti,
            {"caps": {"ES": 30000, "FR": 25000, "DE": 35000, "OTHER": 20000}},
        )

        assert result["status"] == "failed"
        assert result["output"]["amount"] == 28000.0
        assert result["output"]["cap"] == 20000  # OTHER country
        assert result["output"]["passed"] is False

    @pytest.mark.asyncio
    async def test_amount_policy_uses_other_for_unknown_country(self):
        app = Application(
            id=1,
            applicant_name="Test",
            amount=15000,
            monthly_income=3000,
            declared_debts=500,
            country="UNKNOWN",
            loan_purpose="Test",
        )
        executor = AmountPolicyExecutor()
        result = await executor.execute(
            app,
            {"caps": {"ES": 30000, "FR": 25000, "DE": 35000, "OTHER": 20000}},
        )

        assert result["output"]["cap"] == 20000  # Uses OTHER


class TestRiskScoringExecutor:
    @pytest.mark.asyncio
    async def test_risk_scoring_passes_low_risk(self, sample_application):
        executor = RiskScoringExecutor()
        result = await executor.execute(sample_application, {"approve_threshold": 45})

        assert result["status"] == "passed"
        # Risk = (0.125 * 100) + (12000/30000 * 20) = 12.5 + 8 = 20.5
        assert result["output"]["risk"] == pytest.approx(20.5, rel=0.01)
        assert result["output"]["risk"] <= 45

    @pytest.mark.asyncio
    async def test_risk_scoring_fails_high_risk(self, sample_application_high_dti):
        executor = RiskScoringExecutor()
        result = await executor.execute(sample_application_high_dti, {"approve_threshold": 45})

        assert result["status"] == "failed"
        # Risk = (0.60 * 100) + (28000/20000 * 20) = 60 + 28 = 88
        assert result["output"]["risk"] == pytest.approx(88.0, rel=0.01)
        assert result["output"]["risk"] > 45


class TestSentimentCheckExecutor:
    @pytest.mark.asyncio
    async def test_sentiment_check_passes_safe_purpose(self, sample_application):
        executor = SentimentCheckExecutor()
        result = await executor.execute(sample_application, {})

        assert result["status"] == "passed"
        assert result["output"]["found_keywords"] == []

    @pytest.mark.asyncio
    async def test_sentiment_check_fails_risky_keywords(self, sample_application_risky_purpose):
        executor = SentimentCheckExecutor()
        result = await executor.execute(sample_application_risky_purpose, {})

        assert result["status"] == "failed"
        assert "gambling" in result["output"]["found_keywords"]
        assert "crypto" in result["output"]["found_keywords"]

    @pytest.mark.asyncio
    async def test_sentiment_check_custom_keywords(self):
        app = Application(
            id=1,
            applicant_name="Test",
            amount=10000,
            monthly_income=3000,
            declared_debts=500,
            country="ES",
            loan_purpose="betting on sports",
        )
        executor = SentimentCheckExecutor()
        result = await executor.execute(
            app,
            {"risky_keywords": ["betting", "casino", "lottery"]},
        )

        assert result["status"] == "failed"
        assert "betting" in result["output"]["found_keywords"]
