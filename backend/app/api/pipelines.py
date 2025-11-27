from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from app.api.dependencies import get_pipeline_repository
from app.application.use_cases.create_pipeline import CreatePipelineUseCase
from app.domain.repositories.pipeline_repository import IPipelineRepository

router = APIRouter()


class PipelineStepRequest(BaseModel):
    step_type: str = Field(
        ...,
        description="Type of step to execute. Available types: 'dti_rule', 'amount_policy', 'risk_scoring', 'sentiment_check'",
        examples=["dti_rule", "amount_policy", "risk_scoring", "sentiment_check"],
    )
    params: dict = Field(
        default={},
        description="Parameters specific to each step type. See step type documentation for details.",
    )

    class Config:
        json_schema_extra = {
            "examples": [
                {"step_type": "dti_rule", "params": {"max_dti": 0.40}},
                {
                    "step_type": "amount_policy",
                    "params": {"caps": {"ES": 30000, "FR": 25000, "DE": 35000, "OTHER": 20000}},
                },
                {"step_type": "risk_scoring", "params": {"approve_threshold": 45}},
                {
                    "step_type": "sentiment_check",
                    "params": {"risky_keywords": ["gambling", "crypto", "speculation"]},
                },
            ]
        }


class TerminalRuleRequest(BaseModel):
    condition: str = Field(
        ...,
        description="Boolean expression that determines if this rule applies. "
        "Can reference step results (e.g., 'dti_rule.passed', 'risk_scoring.risk <= 45'). "
        "Use 'true' for a catch-all rule.",
        examples=[
            "dti_rule.failed OR amount_policy.failed",
            "risk_scoring.risk <= risk_scoring.approve_threshold",
            "true",
        ],
    )
    status: str = Field(
        ...,
        description="Final status to assign if condition is true. Valid values: 'APPROVED', 'REJECTED', 'NEEDS_REVIEW'",
        examples=["APPROVED", "REJECTED", "NEEDS_REVIEW"],
    )


class PipelineCreateRequest(BaseModel):
    name: str = Field(
        ...,
        description="Name of the pipeline",
        examples=["Default Pipeline", "Strict Pipeline", "Complete Pipeline"],
    )
    steps: list[PipelineStepRequest] = Field(
        ...,
        description="List of steps to execute in order. Each step performs a validation or evaluation.",
        min_length=1,
    )
    terminal_rules: list[TerminalRuleRequest] = Field(
        ...,
        description="List of terminal rules evaluated in order. First matching rule determines final status.",
        min_length=1,
    )

    class Config:
        json_schema_extra = {
            "example": {
                "name": "Standard Loan Pipeline",
                "steps": [
                    {"step_type": "dti_rule", "params": {"max_dti": 0.40}},
                    {
                        "step_type": "amount_policy",
                        "params": {"caps": {"ES": 30000, "FR": 25000, "DE": 35000, "OTHER": 20000}},
                    },
                    {"step_type": "risk_scoring", "params": {"approve_threshold": 45}},
                ],
                "terminal_rules": [
                    {"condition": "dti_rule.failed OR amount_policy.failed", "status": "REJECTED"},
                    {
                        "condition": "risk_scoring.risk <= risk_scoring.approve_threshold",
                        "status": "APPROVED",
                    },
                    {"condition": "true", "status": "NEEDS_REVIEW"},
                ],
            }
        }


class PipelineResponse(BaseModel):
    id: int
    name: str
    steps: list[dict]
    terminal_rules: list[dict]
    created_at: str

    class Config:
        from_attributes = True


class PipelineUpdateRequest(BaseModel):
    name: str | None = None
    steps: list[PipelineStepRequest] | None = None
    terminal_rules: list[TerminalRuleRequest] | None = None


@router.post(
    "/pipelines",
    response_model=PipelineResponse,
    summary="Create a new pipeline",
    description=(
        "Create a new loan evaluation pipeline with configurable steps and terminal rules.\n\n"
        "**Step Types:**\n\n"
        "1. **dti_rule** - Debt-to-Income Ratio Validation\n"
        "   - Validates that the applicant's debt-to-income ratio is below a threshold\n"
        "   - Parameters: max_dti (float, optional, default: 0.40)\n"
        "   - Result fields: dti_rule.passed, dti_rule.failed, dti_rule.dti, dti_rule.max_dti\n\n"
        "2. **amount_policy** - Amount Limit Validation\n"
        "   - Validates that the loan amount is within country-specific limits\n"
        '   - Parameters: caps (dict, optional) - Format: {"ES": 30000, "FR": 25000, "DE": 35000, "OTHER": 20000}\n'
        "   - Result fields: amount_policy.passed, amount_policy.failed, amount_policy.amount, amount_policy.cap, amount_policy.country\n\n"
        "3. **risk_scoring** - Risk Score Calculation\n"
        "   - Calculates a risk score based on DTI and amount ratio\n"
        "   - Parameters: approve_threshold (float, optional, default: 45)\n"
        "   - Result fields: risk_scoring.passed, risk_scoring.failed, risk_scoring.risk, risk_scoring.approve_threshold, risk_scoring.dti, risk_scoring.amount_ratio\n\n"
        "4. **sentiment_check** - Loan Purpose Sentiment Analysis\n"
        "   - Analyzes loan purpose for risky keywords or uses OpenAI for sentiment analysis\n"
        '   - Parameters: risky_keywords (list[str], optional, default: ["gambling", "crypto", "speculation"])\n'
        "   - Result fields: sentiment_check.passed, sentiment_check.failed, sentiment_check.found_keywords, sentiment_check.loan_purpose\n\n"
        "**Terminal Rules:**\n\n"
        "Terminal rules determine the final status of the pipeline execution. They are evaluated in order, and the first matching rule determines the outcome.\n\n"
        "Condition Syntax:\n"
        "- Reference step results: step_type.field (e.g., dti_rule.passed, risk_scoring.risk)\n"
        "- Boolean operators: AND, OR, NOT\n"
        "- Comparisons: <=, >=, ==, !=, <, >\n"
        "- Literal: true (always matches, use as catch-all)\n\n"
        "Status Values: APPROVED, REJECTED, NEEDS_REVIEW"
    ),
    response_description="The created pipeline with its ID and metadata",
    tags=["pipelines"],
)
async def create_pipeline(
    request: PipelineCreateRequest,
    repository: IPipelineRepository = Depends(get_pipeline_repository),
):
    create_use_case = CreatePipelineUseCase(repository=repository)
    pipeline = await create_use_case.execute(
        name=request.name,
        steps=[{"step_type": step.step_type, "params": step.params} for step in request.steps],
        terminal_rules=[
            {"condition": rule.condition, "status": rule.status} for rule in request.terminal_rules
        ],
    )

    if pipeline.id is None:
        raise ValueError("Pipeline must have an ID")

    return PipelineResponse(
        id=pipeline.id,
        name=pipeline.name,
        steps=[{"step_type": step.step_type, "params": step.params} for step in pipeline.steps],
        terminal_rules=[
            {"condition": rule.condition, "status": rule.status} for rule in pipeline.terminal_rules
        ],
        created_at=pipeline.created_at.isoformat() if pipeline.created_at else "",
    )


@router.get("/pipelines", response_model=list[PipelineResponse])
async def get_pipelines(
    repository: IPipelineRepository = Depends(get_pipeline_repository),
):
    pipelines = await repository.get_all()

    return [
        PipelineResponse(
            id=p.id if p.id is not None else 0,  # Fallback, should not happen
            name=p.name,
            steps=[{"step_type": step.step_type, "params": step.params} for step in p.steps],
            terminal_rules=[
                {"condition": rule.condition, "status": rule.status} for rule in p.terminal_rules
            ],
            created_at=p.created_at.isoformat() if p.created_at else "",
        )
        for p in pipelines
        if p.id is not None  # Filter out pipelines without ID
    ]


@router.get("/pipelines/{pipeline_id}", response_model=PipelineResponse)
async def get_pipeline(
    pipeline_id: int,
    repository: IPipelineRepository = Depends(get_pipeline_repository),
):
    pipeline = await repository.get_by_id(pipeline_id)

    if not pipeline:
        raise HTTPException(status_code=404, detail="Pipeline not found")

    if pipeline.id is None:
        raise ValueError("Pipeline must have an ID")

    return PipelineResponse(
        id=pipeline.id,
        name=pipeline.name,
        steps=[{"step_type": step.step_type, "params": step.params} for step in pipeline.steps],
        terminal_rules=[
            {"condition": rule.condition, "status": rule.status} for rule in pipeline.terminal_rules
        ],
        created_at=pipeline.created_at.isoformat() if pipeline.created_at else "",
    )


@router.put("/pipelines/{pipeline_id}", response_model=PipelineResponse)
async def update_pipeline(
    pipeline_id: int,
    request: PipelineUpdateRequest,
    repository: IPipelineRepository = Depends(get_pipeline_repository),
):
    pipeline = await repository.get_by_id(pipeline_id)

    if not pipeline:
        raise HTTPException(status_code=404, detail="Pipeline not found")

    if request.name is not None:
        pipeline.name = request.name

    if request.steps is not None:
        from app.domain.entities.pipeline import PipelineStep

        pipeline.steps = [
            PipelineStep(step_type=step.step_type, params=step.params) for step in request.steps
        ]

    if request.terminal_rules is not None:
        from app.domain.entities.pipeline import TerminalRule

        pipeline.terminal_rules = [
            TerminalRule(condition=rule.condition, status=rule.status)
            for rule in request.terminal_rules
        ]

    updated_pipeline = await repository.update(pipeline)

    if updated_pipeline.id is None:
        raise ValueError("Pipeline must have an ID")

    return PipelineResponse(
        id=updated_pipeline.id,
        name=updated_pipeline.name,
        steps=[
            {"step_type": step.step_type, "params": step.params} for step in updated_pipeline.steps
        ],
        terminal_rules=[
            {"condition": rule.condition, "status": rule.status}
            for rule in updated_pipeline.terminal_rules
        ],
        created_at=updated_pipeline.created_at.isoformat() if updated_pipeline.created_at else "",
    )


@router.delete("/pipelines/{pipeline_id}")
async def delete_pipeline(
    pipeline_id: int,
    repository: IPipelineRepository = Depends(get_pipeline_repository),
):
    pipeline = await repository.get_by_id(pipeline_id)

    if not pipeline:
        raise HTTPException(status_code=404, detail="Pipeline not found")

    await repository.delete(pipeline_id)

    return {"message": "Pipeline deleted successfully"}
