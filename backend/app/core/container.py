import logging

from dependency_injector import containers, providers
from sqlalchemy.ext.asyncio import create_async_engine

from app.core.logging import get_logger
from app.domain.services.pipeline_executor import PipelineExecutor
from app.domain.services.step_executors import (
    AmountPolicyExecutor,
    DTIRuleExecutor,
    RiskScoringExecutor,
    SentimentCheckExecutor,
)
from app.infrastructure.services.openai_service import OpenAIService


class Container(containers.DeclarativeContainer):
    config = providers.Configuration()

    @staticmethod
    def _create_logger(name: str) -> logging.Logger:
        return get_logger(name)

    logger = providers.Factory(_create_logger)

    def _create_engine(self):
        database_url = self.config.database_url()
        async_database_url = database_url.replace("postgresql://", "postgresql+asyncpg://")
        return create_async_engine(async_database_url, echo=True)

    database_engine = providers.Singleton(_create_engine)

    openai_service = providers.Factory(
        OpenAIService,
        api_key=config.openai_api_key,
        logger=providers.Factory(logger, name="app.infrastructure.services.openai_service"),
    )

    dti_rule_executor = providers.Factory(DTIRuleExecutor)
    amount_policy_executor = providers.Factory(AmountPolicyExecutor)
    risk_scoring_executor = providers.Factory(RiskScoringExecutor)
    sentiment_check_executor = providers.Factory(
        SentimentCheckExecutor,
        openai_service=openai_service,
    )

    pipeline_executor = providers.Factory(
        PipelineExecutor,
        step_executors=providers.Dict(
            dti_rule=dti_rule_executor,
            amount_policy=amount_policy_executor,
            risk_scoring=risk_scoring_executor,
            sentiment_check=sentiment_check_executor,
        ),
        logger=providers.Factory(logger, name="app.domain.services.pipeline_executor"),
    )
