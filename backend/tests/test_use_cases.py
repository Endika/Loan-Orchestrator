from datetime import UTC, datetime
from unittest.mock import AsyncMock

import pytest

from app.application.use_cases.create_application import CreateApplicationUseCase
from app.application.use_cases.run_pipeline import RunPipelineUseCase
from app.domain.entities.application import Application
from app.domain.entities.run import Run, RunStatus
from app.domain.services.pipeline_executor import PipelineExecutor
from app.domain.services.step_executors import (
    AmountPolicyExecutor,
    DTIRuleExecutor,
    RiskScoringExecutor,
)


class TestCreateApplicationUseCase:
    @pytest.mark.asyncio
    async def test_create_application_success(self):
        mock_repository = AsyncMock()
        mock_repository.create.return_value = Application(
            id=1,
            applicant_name="Ana",
            amount=12000.0,
            monthly_income=4000.0,
            declared_debts=500.0,
            country="ES",
            loan_purpose="Home renovation",
        )

        use_case = CreateApplicationUseCase(repository=mock_repository)
        result = await use_case.execute(
            applicant_name="Ana",
            amount=12000.0,
            monthly_income=4000.0,
            declared_debts=500.0,
            country="ES",
            loan_purpose="Home renovation",
        )

        assert result.id == 1
        assert result.applicant_name == "Ana"
        assert result.amount == 12000.0
        mock_repository.create.assert_called_once()


class TestRunPipelineUseCase:
    @pytest.mark.asyncio
    async def test_run_pipeline_success(self, sample_application, default_pipeline):
        mock_app_repo = AsyncMock()
        mock_app_repo.get_by_id.return_value = sample_application

        mock_pipeline_repo = AsyncMock()
        mock_pipeline_repo.get_by_id.return_value = default_pipeline

        mock_run_repo = AsyncMock()
        expected_run = Run(
            id=1,
            application_id=sample_application.id,
            pipeline_id=default_pipeline.id,
            status=RunStatus.APPROVED,
            logs=[],
            created_at=datetime.now(UTC),
            completed_at=datetime.now(UTC),
        )
        mock_run_repo.create.return_value = expected_run

        step_executors = {
            "dti_rule": DTIRuleExecutor(),
            "amount_policy": AmountPolicyExecutor(),
            "risk_scoring": RiskScoringExecutor(),
        }
        pipeline_executor = PipelineExecutor(step_executors)

        use_case = RunPipelineUseCase(
            application_repository=mock_app_repo,
            pipeline_repository=mock_pipeline_repo,
            run_repository=mock_run_repo,
            pipeline_executor=pipeline_executor,
        )

        result = await use_case.execute(
            application_id=sample_application.id or 1,
            pipeline_id=default_pipeline.id or 1,
        )

        assert result.status == RunStatus.APPROVED
        mock_app_repo.get_by_id.assert_called_once()
        mock_pipeline_repo.get_by_id.assert_called_once()
        mock_run_repo.create.assert_called_once()

    @pytest.mark.asyncio
    async def test_run_pipeline_application_not_found(self, default_pipeline):
        mock_app_repo = AsyncMock()
        mock_app_repo.get_by_id.return_value = None

        mock_pipeline_repo = AsyncMock()
        mock_pipeline_repo.get_by_id.return_value = default_pipeline

        mock_run_repo = AsyncMock()

        step_executors = {
            "dti_rule": DTIRuleExecutor(),
            "amount_policy": AmountPolicyExecutor(),
            "risk_scoring": RiskScoringExecutor(),
        }
        pipeline_executor = PipelineExecutor(step_executors)

        use_case = RunPipelineUseCase(
            application_repository=mock_app_repo,
            pipeline_repository=mock_pipeline_repo,
            run_repository=mock_run_repo,
            pipeline_executor=pipeline_executor,
        )

        with pytest.raises(ValueError, match="Application.*not found"):
            await use_case.execute(application_id=999, pipeline_id=1)

    @pytest.mark.asyncio
    async def test_run_pipeline_pipeline_not_found(self, sample_application):
        mock_app_repo = AsyncMock()
        mock_app_repo.get_by_id.return_value = sample_application

        mock_pipeline_repo = AsyncMock()
        mock_pipeline_repo.get_by_id.return_value = None

        mock_run_repo = AsyncMock()

        step_executors = {
            "dti_rule": DTIRuleExecutor(),
            "amount_policy": AmountPolicyExecutor(),
            "risk_scoring": RiskScoringExecutor(),
        }
        pipeline_executor = PipelineExecutor(step_executors)

        use_case = RunPipelineUseCase(
            application_repository=mock_app_repo,
            pipeline_repository=mock_pipeline_repo,
            run_repository=mock_run_repo,
            pipeline_executor=pipeline_executor,
        )

        with pytest.raises(ValueError, match="Pipeline.*not found"):
            await use_case.execute(application_id=1, pipeline_id=999)
