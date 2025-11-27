import logging
from datetime import UTC
from typing import Any

from app.core.logging import get_logger
from app.domain.entities.application import Application
from app.domain.entities.pipeline import Pipeline
from app.domain.entities.run import Run, RunStatus, StepLog
from app.domain.services.step_executors import IStepExecutor


class PipelineExecutor:
    def __init__(
        self, step_executors: dict[str, IStepExecutor], logger: logging.Logger | None = None
    ):
        self.step_executors = step_executors
        self.logger = logger or get_logger(__name__)

    async def execute(self, application: Application, pipeline: Pipeline) -> Run:
        self.logger.info(
            "Starting pipeline execution",
            extra={
                "extra_data": {
                    "application_id": application.id,
                    "pipeline_id": pipeline.id,
                    "pipeline_name": pipeline.name,
                    "steps_count": len(pipeline.steps),
                }
            },
        )

        logs: list[StepLog] = []
        step_results: dict[str, dict[str, Any]] = {}

        for step in pipeline.steps:
            executor = self.step_executors.get(step.step_type)
            if not executor:
                error_msg = f"Unknown step type: {step.step_type}"
                self.logger.error(
                    "Unknown step type",
                    extra={"extra_data": {"step_type": step.step_type}},
                )
                logs.append(
                    StepLog(
                        step_type=step.step_type,
                        status="error",
                        output={},
                        message=error_msg,
                    )
                )
                continue

            try:
                self.logger.debug(
                    "Executing step",
                    extra={"extra_data": {"step_type": step.step_type, "params": step.params}},
                )
                result = await executor.execute(application, step.params)
                step_results[step.step_type] = result
                logs.append(
                    StepLog(
                        step_type=step.step_type,
                        status=result["status"],
                        output=result["output"],
                        message=result.get("message"),
                    )
                )
                self.logger.info(
                    "Step completed",
                    extra={
                        "extra_data": {
                            "step_type": step.step_type,
                            "status": result["status"],
                        }
                    },
                )
            except Exception as e:
                self.logger.error(
                    "Step execution failed",
                    extra={
                        "extra_data": {
                            "step_type": step.step_type,
                            "error": str(e),
                            "error_type": type(e).__name__,
                        }
                    },
                    exc_info=True,
                )
                logs.append(
                    StepLog(
                        step_type=step.step_type,
                        status="error",
                        output={},
                        message=str(e),
                    )
                )

        final_status = self._evaluate_terminal_rules(pipeline.terminal_rules, step_results)

        self.logger.info(
            "Pipeline execution completed",
            extra={
                "extra_data": {
                    "application_id": application.id,
                    "pipeline_id": pipeline.id,
                    "final_status": final_status.value,
                }
            },
        )

        # Datadog metrics (commented - uncomment when ready)
        # from app.core.datadog_handler import send_metric_to_datadog
        # from app.core.config import settings
        #
        # if settings.datadog_enabled:
        #     # Send pipeline execution metric
        #     send_metric_to_datadog(
        #         "loan.pipeline.executed",
        #         1.0,
        #         metric_type="count",
        #         tags=[
        #             f"pipeline_id:{pipeline.id}",
        #             f"status:{final_status.value}",
        #         ],
        #     )
        #     # Send pipeline duration if you track it
        #     # execution_time = (datetime.utcnow() - start_time).total_seconds()
        #     # send_metric_to_datadog(
        #     #     "loan.pipeline.duration",
        #     #     execution_time,
        #     #     metric_type="histogram",
        #     #     tags=[f"pipeline_id:{pipeline.id}"],
        #     # )

        from datetime import datetime

        # Validate that IDs are not None
        if application.id is None:
            raise ValueError("Application must have an ID")
        if pipeline.id is None:
            raise ValueError("Pipeline must have an ID")

        run = Run(
            id=None,
            application_id=application.id,
            pipeline_id=pipeline.id,
            status=final_status,
            logs=logs,
            created_at=datetime.now(UTC),
            completed_at=datetime.now(UTC),
        )

        return run

    def _evaluate_terminal_rules(
        self,
        terminal_rules: list[Any],
        step_results: dict[str, dict[str, Any]],
    ) -> RunStatus:
        for rule in terminal_rules:
            condition = rule.condition
            status_str = rule.status

            if self._evaluate_condition(condition, step_results):
                return RunStatus(status_str)

        return RunStatus.NEEDS_REVIEW

    def _evaluate_condition(self, condition: str, step_results: dict[str, dict[str, Any]]) -> bool:
        condition = condition.strip()

        if condition.lower() == "true":
            return True

        if condition.lower() == "false":
            return False

        if ".failed" in condition.lower():
            parts = condition.split(" OR ")
            for part in parts:
                part = part.strip()
                if part.endswith(".failed"):
                    step_name = part.replace(".failed", "").strip()
                    step_result = step_results.get(step_name, {})
                    if step_result.get("status") == "failed":
                        return True
            return False

        if "<=" in condition or ">=" in condition or "==" in condition:
            try:
                return self._evaluate_comparison(condition, step_results)
            except Exception:
                return False

        return False

    def _evaluate_comparison(self, condition: str, step_results: dict[str, dict[str, Any]]) -> bool:
        if "<=" in condition:
            parts = condition.split("<=")
            left = parts[0].strip()
            right = parts[1].strip()
            left_val = self._get_value(left, step_results)
            right_val = self._get_value(right, step_results)
            return bool(left_val <= right_val)

        if ">=" in condition:
            parts = condition.split(">=")
            left = parts[0].strip()
            right = parts[1].strip()
            left_val = self._get_value(left, step_results)
            right_val = self._get_value(right, step_results)
            return bool(left_val >= right_val)

        if "==" in condition:
            parts = condition.split("==")
            left = parts[0].strip()
            right = parts[1].strip()
            left_val = self._get_value(left, step_results)
            right_val = self._get_value(right, step_results)
            return bool(left_val == right_val)

        return False

    def _get_value(self, path: str, step_results: dict[str, dict[str, Any]]) -> Any:
        parts = path.split(".")
        if len(parts) == 2:
            step_name, field_name = parts
            step_result = step_results.get(step_name, {})
            output = step_result.get("output", {})
            return output.get(field_name, 0)

        try:
            return float(path)
        except ValueError:
            return 0
