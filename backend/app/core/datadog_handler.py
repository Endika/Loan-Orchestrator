"""Datadog integration handler for logging and metrics (commented implementation).

This module provides a commented implementation for sending logs and metrics to Datadog.
To enable it:
1. Uncomment the code below
2. Install datadog library: pip install datadog
3. Add datadog configuration to .env file
4. Import and use DatadogLogHandler in logging.py

Example .env configuration:
    DATADOG_ENABLED=true
    DATADOG_API_KEY=your_api_key_here
    DATADOG_SERVICE=loan-orchestrator
    DATADOG_ENV=production
"""

import logging

# Uncomment when ready to use Datadog:
# from datadog import initialize, api, statsd
# import httpx


class DatadogLogHandler(logging.Handler):
    def __init__(
        self,
        api_key: str,
        service: str = "loan-orchestrator",
        env: str = "production",
        host: str = "https://http-intake.logs.datadoghq.com",
        source: str = "python",
        tags: list | None = None,
    ):
        # Uncomment when ready:
        # super().__init__()
        # self.api_key = api_key
        # self.service = service
        # self.env = env
        # self.host = host
        # self.source = source
        # self.tags = tags or []
        # self.url = f"{host}/v1/input/{api_key}"
        pass

    def emit(self, record: logging.LogRecord) -> None:
        # Uncomment when ready to use:
        # try:
        #     # Format the log message
        #     log_data = {
        #         "timestamp": int(record.created * 1000),  # Datadog expects milliseconds
        #         "status": self._map_level_to_status(record.levelname),
        #         "service": self.service,
        #         "source": self.source,
        #         "message": record.getMessage(),
        #         "logger": {
        #             "name": record.name,
        #         },
        #         "dd": {
        #             "env": self.env,
        #         },
        #     }
        #
        #     # Add exception info if present
        #     if record.exc_info:
        #         log_data["error"] = {
        #             "kind": record.exc_info[0].__name__ if record.exc_info[0] else None,
        #             "message": str(record.exc_info[1]) if record.exc_info[1] else None,
        #             "stack": self.format(record),
        #         }
        #
        #     # Add extra data if present
        #     if hasattr(record, "extra_data"):
        #         log_data.update(record.extra_data)
        #
        #     # Prepare tags
        #     tags = self.tags + [
        #         f"level:{record.levelname.lower()}",
        #         f"logger:{record.name}",
        #         f"module:{record.module}",
        #     ]
        #
        #     # Send to Datadog (async would be better, but this is a simple example)
        #     # In production, consider using a background thread or async queue
        #     import httpx
        #     with httpx.Client(timeout=2.0) as client:
        #         response = client.post(
        #             self.url,
        #             json=log_data,
        #             headers={
        #                 "Content-Type": "application/json",
        #                 "DD-API-KEY": self.api_key,
        #             },
        #             params={"ddsource": self.source, "ddtags": ",".join(tags)},
        #         )
        #         response.raise_for_status()
        #
        # except Exception:
        #     # Don't let Datadog errors break the application
        #     # Log to console as fallback
        #     self.handleError(record)
        pass

    def _map_level_to_status(
        self,
        level: str,  # noqa: ARG002
    ) -> str:
        # Uncomment when ready:
        # mapping = {
        #     "DEBUG": "debug",
        #     "INFO": "info",
        #     "WARNING": "warn",
        #     "ERROR": "error",
        #     "CRITICAL": "error",
        # }
        # return mapping.get(level, "info")
        return "info"


def send_metric_to_datadog(
    metric_name: str,  # noqa: ARG001
    value: float,  # noqa: ARG001
    metric_type: str = "gauge",  # noqa: ARG001
    tags: list | None = None,  # noqa: ARG001
    api_key: str | None = None,  # noqa: ARG001
    host: str = "https://api.datadoghq.com",  # noqa: ARG001
) -> None:
    # Uncomment when ready to use:
    # from app.core.config import settings
    #
    # if not api_key:
    #     api_key = settings.datadog_api_key
    #
    # if not api_key:
    #     return  # Silently fail if no API key configured
    #
    # tags = tags or []
    # tags.append(f"service:{settings.datadog_service}")
    # tags.append(f"env:{settings.datadog_env}")
    #
    # # Option 1: Using Datadog Python library (requires: pip install datadog)
    # # from datadog import statsd
    # # statsd.increment(metric_name, value, tags=tags)
    #
    # # Option 2: Using HTTP API directly
    # import httpx
    # metric_data = {
    #     "series": [
    #         {
    #             "metric": metric_name,
    #             "points": [[int(datetime.utcnow().timestamp()), value]],
    #             "type": metric_type,
    #             "tags": tags,
    #         }
    #     ]
    # }
    #
    # try:
    #     with httpx.Client(timeout=2.0) as client:
    #         response = client.post(
    #             f"{host}/api/v1/series",
    #             json=metric_data,
    #             headers={
    #                 "Content-Type": "application/json",
    #                 "DD-API-KEY": api_key,
    #             },
    #         )
    #         response.raise_for_status()
    # except Exception:
    #     # Don't let Datadog errors break the application
    #     pass
    pass


def send_event_to_datadog(
    title: str,  # noqa: ARG001
    text: str,  # noqa: ARG001
    alert_type: str = "info",  # noqa: ARG001
    tags: list | None = None,  # noqa: ARG001
    api_key: str | None = None,  # noqa: ARG001
    host: str = "https://api.datadoghq.com",  # noqa: ARG001
) -> None:
    # Uncomment when ready to use:
    # from app.core.config import settings
    #
    # if not api_key:
    #     api_key = settings.datadog_api_key
    #
    # if not api_key:
    #     return
    #
    # tags = tags or []
    # tags.append(f"service:{settings.datadog_service}")
    # tags.append(f"env:{settings.datadog_env}")
    #
    # event_data = {
    #     "title": title,
    #     "text": text,
    #     "alert_type": alert_type,
    #     "tags": tags,
    # }
    #
    # try:
    #     import httpx
    #     with httpx.Client(timeout=2.0) as client:
    #         response = client.post(
    #             f"{host}/api/v1/events",
    #             json=event_data,
    #             headers={
    #                 "Content-Type": "application/json",
    #                 "DD-API-KEY": api_key,
    #             },
    #         )
    #         response.raise_for_status()
    # except Exception:
    #     pass
    pass
