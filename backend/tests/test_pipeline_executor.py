from datetime import UTC

import pytest

from app.domain.entities.run import RunStatus
from app.domain.services.pipeline_executor import PipelineExecutor
from app.domain.services.step_executors import (
    AmountPolicyExecutor,
    DTIRuleExecutor,
    RiskScoringExecutor,
    SentimentCheckExecutor,
)


class TestPipelineExecutor:
    @pytest.mark.asyncio
    async def test_pipeline_execution_approved(self, sample_application, default_pipeline):
        step_executors = {
            "dti_rule": DTIRuleExecutor(),
            "amount_policy": AmountPolicyExecutor(),
            "risk_scoring": RiskScoringExecutor(),
        }

        executor = PipelineExecutor(step_executors)
        run = await executor.execute(sample_application, default_pipeline)

        assert run.status == RunStatus.APPROVED
        assert len(run.logs) == 3
        assert run.logs[0].step_type == "dti_rule"
        assert run.logs[0].status == "passed"
        assert run.logs[1].step_type == "amount_policy"
        assert run.logs[1].status == "passed"
        assert run.logs[2].step_type == "risk_scoring"
        assert run.logs[2].status == "passed"

    @pytest.mark.asyncio
    async def test_pipeline_execution_rejected_dti(
        self, sample_application_high_dti, default_pipeline
    ):
        step_executors = {
            "dti_rule": DTIRuleExecutor(),
            "amount_policy": AmountPolicyExecutor(),
            "risk_scoring": RiskScoringExecutor(),
        }

        executor = PipelineExecutor(step_executors)
        run = await executor.execute(sample_application_high_dti, default_pipeline)

        assert run.status == RunStatus.REJECTED
        assert run.logs[0].status == "failed"  # DTI rule fails

    @pytest.mark.asyncio
    async def test_pipeline_execution_rejected_risky_purpose(
        self, sample_application_risky_purpose, default_pipeline
    ):
        from app.domain.entities.pipeline import PipelineStep, TerminalRule

        pipeline_with_sentiment = default_pipeline
        pipeline_with_sentiment.steps.append(PipelineStep(step_type="sentiment_check", params={}))
        pipeline_with_sentiment.terminal_rules.insert(
            0,
            TerminalRule(
                condition="sentiment_check.failed",
                status="REJECTED",
            ),
        )

        step_executors = {
            "dti_rule": DTIRuleExecutor(),
            "amount_policy": AmountPolicyExecutor(),
            "risk_scoring": RiskScoringExecutor(),
            "sentiment_check": SentimentCheckExecutor(),
        }

        executor = PipelineExecutor(step_executors)
        run = await executor.execute(sample_application_risky_purpose, pipeline_with_sentiment)

        assert run.status == RunStatus.REJECTED
        sentiment_log = next((log for log in run.logs if log.step_type == "sentiment_check"), None)
        assert sentiment_log is not None
        assert sentiment_log.status == "failed"

    @pytest.mark.asyncio
    async def test_pipeline_execution_unknown_step_type(self, sample_application, default_pipeline):
        from app.domain.entities.pipeline import PipelineStep

        step_executors = {
            "dti_rule": DTIRuleExecutor(),
        }

        pipeline_with_unknown = default_pipeline
        pipeline_with_unknown.steps.append(PipelineStep(step_type="unknown_step", params={}))

        executor = PipelineExecutor(step_executors)
        run = await executor.execute(sample_application, pipeline_with_unknown)

        # Should continue execution despite unknown step
        assert len(run.logs) > 0
        unknown_log = next((log for log in run.logs if log.step_type == "unknown_step"), None)
        assert unknown_log is not None
        assert unknown_log.status == "error"

    @pytest.mark.asyncio
    async def test_terminal_rules_evaluation(self, sample_application, default_pipeline):
        step_executors = {
            "dti_rule": DTIRuleExecutor(),
            "amount_policy": AmountPolicyExecutor(),
            "risk_scoring": RiskScoringExecutor(),
        }

        executor = PipelineExecutor(step_executors)
        run = await executor.execute(sample_application, default_pipeline)

        # All steps pass, risk is low, so should be APPROVED
        assert run.status == RunStatus.APPROVED

    @pytest.mark.asyncio
    async def test_terminal_rules_fallback_to_needs_review(self):
        from datetime import datetime

        from app.domain.entities.application import Application
        from app.domain.entities.pipeline import Pipeline, PipelineStep, TerminalRule

        app = Application(
            id=1,
            applicant_name="Test",
            amount=20000,
            monthly_income=3000,
            declared_debts=900,
            country="FR",
            loan_purpose="Test",
        )

        pipeline = Pipeline(
            id=1,
            name="Test Pipeline",
            steps=[
                PipelineStep(step_type="risk_scoring", params={"approve_threshold": 30}),
            ],
            terminal_rules=[
                TerminalRule(condition="risk_scoring.risk <= 30", status="APPROVED"),
                TerminalRule(condition="risk_scoring.risk > 50", status="REJECTED"),
            ],
            created_at=datetime.now(UTC),
        )

        step_executors = {
            "risk_scoring": RiskScoringExecutor(),
        }

        executor = PipelineExecutor(step_executors)
        run = await executor.execute(app, pipeline)

        # Risk will be between 30 and 50, so no rule matches -> NEEDS_REVIEW
        assert run.status == RunStatus.NEEDS_REVIEW
