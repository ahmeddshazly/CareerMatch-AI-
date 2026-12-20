import json
import logging
from datetime import UTC, datetime


class JsonFormatter(logging.Formatter):
	def format(self, record: logging.LogRecord) -> str:
		# Deliberately allowlist fields; never serialize request/exception objects.
		return json.dumps(
			{
				"timestamp": datetime.now(UTC).isoformat(),
				"level": record.levelname,
				"event": "http_request",
				"request_id": getattr(record, "request_id", None),
				"method": getattr(record, "method", None),
				"route": getattr(record, "route", None),
				"status": getattr(record, "status", None),
				"duration_ms": getattr(record, "duration_ms", None),
			}
		)


def configure_logging(level: str) -> logging.Logger:
	logger = logging.getLogger("careermatch")
	if not logger.handlers:
		handler = logging.StreamHandler()
		handler.setFormatter(JsonFormatter())
		logger.addHandler(handler)
	logger.setLevel(level)
	logger.propagate = False
	return logger
