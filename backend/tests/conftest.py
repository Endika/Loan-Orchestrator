from datetime import UTC, datetime

import pytest

from app.domain.entities.application import Application
from app.domain.entities.pipeline import Pipeline, PipelineStep, TerminalRule


@pytest.fixture
def sample_application() -> Application:
    return Application(
        id=1,
        applicant_name="Ana",
        amount=12000.0,
        monthly_income=4000.0,
        declared_debts=500.0,
        country="ES",
        loan_purpose="Home renovation",
        created_at=datetime.now(UTC),
    )


@pytest.fixture
def sample_application_high_dti() -> Application:
    return Application(
        id=2,
        applicant_name="Luis",
        amount=28000.0,
        monthly_income=2000.0,
        declared_debts=1200.0,
        country="OTHER",
        loan_purpose="Business expansion",
        created_at=datetime.now(UTC),
    )


@pytest.fixture
def sample_application_risky_purpose() -> Application:
    return Application(
        id=3,
        applicant_name="Eva",
        amount=15000.0,
        monthly_income=5000.0,
        declared_debts=200.0,
        country="ES",
        loan_purpose="gambling and crypto speculation",
        created_at=datetime.now(UTC),
    )


@pytest.fixture
def default_pipeline() -> Pipeline:
    return Pipeline(
        id=1,
        name="Default Pipeline",
        steps=[
            PipelineStep(step_type="dti_rule", params={"max_dti": 0.40}),
            PipelineStep(
                step_type="amount_policy",
                params={"caps": {"ES": 30000, "FR": 25000, "DE": 35000, "OTHER": 20000}},
            ),
            PipelineStep(step_type="risk_scoring", params={"approve_threshold": 45}),
        ],
        terminal_rules=[
            TerminalRule(
                condition="dti_rule.failed OR amount_policy.failed",
                status="REJECTED",
            ),
            TerminalRule(
                condition="risk_scoring.risk <= risk_scoring.approve_threshold",
                status="APPROVED",
            ),
            TerminalRule(condition="true", status="NEEDS_REVIEW"),
        ],
        created_at=datetime.now(UTC),
    )
