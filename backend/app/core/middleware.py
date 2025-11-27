import time
from collections.abc import Callable

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse

from app.core.logging import get_logger

logger = get_logger(__name__)


class LoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        start_time = time.time()

        request_id = request.headers.get("X-Request-ID", "unknown")

        logger.info(
            "Request started",
            extra={
                "extra_data": {
                    "request_id": request_id,
                    "method": request.method,
                    "path": request.url.path,
                    "query_params": str(request.query_params),
                    "client": request.client.host if request.client else None,
                }
            },
        )

        try:
            response = await call_next(request)
            process_time = time.time() - start_time

            logger.info(
                "Request completed",
                extra={
                    "extra_data": {
                        "request_id": request_id,
                        "method": request.method,
                        "path": request.url.path,
                        "status_code": response.status_code,
                        "process_time": f"{process_time:.3f}s",
                    }
                },
            )

            # Datadog metrics (commented - uncomment when ready)
            # from app.core.datadog_handler import send_metric_to_datadog
            # from app.core.config import settings
            #
            # if settings.datadog_enabled:
            #     # Send request duration metric
            #     send_metric_to_datadog(
            #         "http.request.duration",
            #         process_time,
            #         metric_type="histogram",
            #         tags=[
            #             f"method:{request.method}",
            #             f"path:{request.url.path}",
            #             f"status:{response.status_code}",
            #         ],
            #     )
            #     # Send request count metric
            #     send_metric_to_datadog(
            #         "http.request.count",
            #         1.0,
            #         metric_type="count",
            #         tags=[
            #             f"method:{request.method}",
            #             f"path:{request.url.path}",
            #             f"status:{response.status_code}",
            #         ],
            #     )

            response.headers["X-Process-Time"] = str(process_time)
            return response  # type: ignore[no-any-return]

        except Exception as e:
            process_time = time.time() - start_time

            logger.error(
                "Request failed",
                extra={
                    "extra_data": {
                        "request_id": request_id,
                        "method": request.method,
                        "path": request.url.path,
                        "error": str(e),
                        "error_type": type(e).__name__,
                        "process_time": f"{process_time:.3f}s",
                    }
                },
                exc_info=True,
            )

            # Datadog error metric (commented - uncomment when ready)
            # from app.core.datadog_handler import send_metric_to_datadog, send_event_to_datadog
            # from app.core.config import settings
            #
            # if settings.datadog_enabled:
            #     # Send error count metric
            #     send_metric_to_datadog(
            #         "http.request.error",
            #         1.0,
            #         metric_type="count",
            #         tags=[
            #             f"method:{request.method}",
            #             f"path:{request.url.path}",
            #             f"error_type:{type(e).__name__}",
            #         ],
            #     )
            #     # Send error event for critical errors
            #     if response.status_code >= 500:
            #         send_event_to_datadog(
            #             f"Server Error: {type(e).__name__}",
            #             f"Error in {request.method} {request.url.path}: {str(e)}",
            #             alert_type="error",
            #             tags=[
            #                 f"method:{request.method}",
            #                 f"path:{request.url.path}",
            #                 f"error_type:{type(e).__name__}",
            #             ],
            #         )

            return JSONResponse(
                status_code=500,
                content={
                    "detail": "Internal server error",
                    "request_id": request_id,
                },
            )


class ErrorHandlingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        try:
            return await call_next(request)  # type: ignore[no-any-return]
        except Exception as e:
            logger.exception(
                "Unhandled exception",
                extra={
                    "extra_data": {
                        "method": request.method,
                        "path": request.url.path,
                        "error": str(e),
                        "error_type": type(e).__name__,
                    }
                },
            )

            return JSONResponse(
                status_code=500,
                content={
                    "detail": "An unexpected error occurred",
                    "error_type": type(e).__name__,
                },
            )
