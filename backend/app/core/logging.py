import json
import logging
import sys
from datetime import UTC, datetime
from pathlib import Path

from app.core.config import settings


class JSONFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        log_data = {
            "timestamp": datetime.now(UTC).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno,
        }

        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)

        if hasattr(record, "extra_data"):
            log_data["extra"] = record.extra_data
        else:
            extra = {}
            for key, value in record.__dict__.items():
                if key not in [
                    "name",
                    "msg",
                    "args",
                    "created",
                    "filename",
                    "funcName",
                    "levelname",
                    "levelno",
                    "lineno",
                    "module",
                    "msecs",
                    "message",
                    "pathname",
                    "process",
                    "processName",
                    "relativeCreated",
                    "thread",
                    "threadName",
                    "exc_info",
                    "exc_text",
                    "stack_info",
                ]:
                    extra[key] = value
            if extra:
                log_data["extra"] = extra

        return json.dumps(log_data)


class TextFormatter(logging.Formatter):
    def __init__(self):
        super().__init__(
            fmt="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )


def setup_logging(
    log_level: str | None = None,
    log_format: str | None = None,
    log_file: str | None = None,
) -> logging.Logger:
    level = log_level or settings.log_level
    fmt = log_format or settings.log_format
    file_path = log_file or settings.log_file

    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, level.upper(), logging.INFO))

    handlers: list[logging.Handler] = []

    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(getattr(logging, level.upper(), logging.INFO))

    formatter: JSONFormatter | TextFormatter = TextFormatter()
    if fmt.lower() == "json":
        formatter = JSONFormatter()

    console_handler.setFormatter(formatter)
    handlers.append(console_handler)

    if file_path:
        log_path = Path(file_path)
        log_path.parent.mkdir(parents=True, exist_ok=True)

        file_handler = logging.FileHandler(file_path)
        file_handler.setLevel(getattr(logging, level.upper(), logging.INFO))
        file_handler.setFormatter(formatter)
        handlers.append(file_handler)

    for handler in handlers:
        root_logger.addHandler(handler)

    # Datadog integration (commented - uncomment when ready to use)
    # To enable:
    # 1. Uncomment the code below
    # 2. Add datadog configuration to settings
    # 3. Install datadog: pip install datadog
    # 4. Or use HTTP API directly (httpx is already in requirements)
    #
    # from app.core.datadog_handler import DatadogLogHandler
    # if settings.datadog_enabled and settings.datadog_api_key:
    #     datadog_handler = DatadogLogHandler(
    #         api_key=settings.datadog_api_key,
    #         service=settings.datadog_service,
    #         env=settings.datadog_env,
    #         tags=[
    #             f"env:{settings.datadog_env}",
    #             f"service:{settings.datadog_service}",
    #         ],
    #     )
    #     datadog_handler.setLevel(logging.INFO)  # Only send INFO and above to Datadog
    #     root_logger.addHandler(datadog_handler)

    root_logger.info(
        "Logging configured",
        extra={"extra_data": {"level": level, "format": fmt, "file": file_path}},
    )

    return root_logger


def get_logger(name: str) -> logging.Logger:
    return logging.getLogger(name)


setup_logging()
