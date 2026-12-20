import json
import logging

import pytest
from fastapi import FastAPI
from httpx import AsyncClient

from app.core.logging import JsonFormatter

pytestmark = pytest.mark.anyio


@pytest.mark.parametrize(
	"origin,allowed", [("http://localhost:3000", True), ("https://unlisted.example", False)]
)
async def test_cors_preflight(client: AsyncClient, origin: str, allowed: bool) -> None:
	response = await client.options(
		"/api/v1/health",
		headers={
			"Origin": origin,
			"Access-Control-Request-Method": "GET",
		},
	)
	assert response.status_code == (200 if allowed else 400)
	assert response.headers.get("access-control-allow-origin") == (origin if allowed else None)


async def test_request_log_omits_raw_path_query_and_headers(
	client: AsyncClient, caplog: pytest.LogCaptureFixture
) -> None:
	logger = logging.getLogger("careermatch")
	logger.addHandler(caplog.handler)
	try:
		response = await client.get(
			"/unknown-private-marker?token=private-query-marker",
			headers={
				"Authorization": "Bearer private-header-marker",
				"X-Request-ID": "untrusted-id",
			},
		)
	finally:
		logger.removeHandler(caplog.handler)
	record = next(record for record in caplog.records if record.name == "careermatch")
	formatted = JsonFormatter().format(record)
	assert "private-" not in formatted
	fields = json.loads(formatted)
	assert fields["route"] == "unmatched"
	assert fields["request_id"] == response.headers["x-request-id"]
	assert fields["request_id"] != "untrusted-id"
	assert fields["status"] == 404


async def test_unexpected_error_is_sanitized(app: FastAPI, client: AsyncClient) -> None:
	@app.get("/test-error")
	def fail() -> None:
		raise RuntimeError("private-exception-marker")

	response = await client.get("/test-error")
	assert response.status_code == 500
	assert response.json()["error"]["code"] == "INTERNAL_ERROR"
	assert "private-exception-marker" not in response.text
