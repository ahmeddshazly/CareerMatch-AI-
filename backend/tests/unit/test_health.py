from unittest.mock import Mock
from uuid import UUID

import pytest
from fastapi import FastAPI
from httpx import AsyncClient
from sqlalchemy.exc import OperationalError, TimeoutError
from sqlalchemy.orm import Session

from app.db.session import get_session

pytestmark = pytest.mark.anyio


async def test_readiness_contract(app: FastAPI, client: AsyncClient) -> None:
	session = Mock(spec=Session)
	app.dependency_overrides[get_session] = lambda: session
	response = await client.get("/api/v1/health")
	assert response.status_code == 200
	assert response.json() == {"status": "ok"}
	assert response.headers["cache-control"] == "no-store"
	UUID(response.headers["x-request-id"])
	session.execute.assert_called_once()


@pytest.mark.parametrize(
	"error",
	[
		OperationalError("SELECT 1", {}, Exception("sensitive-database-detail")),
		TimeoutError("sensitive-database-detail"),
	],
)
async def test_readiness_failure_is_sanitized(
	app: FastAPI, client: AsyncClient, error: OperationalError | TimeoutError
) -> None:
	session = Mock(spec=Session)
	session.execute.side_effect = error
	app.dependency_overrides[get_session] = lambda: session
	response = await client.get("/api/v1/health")
	assert response.status_code == 503
	assert response.json() == {
		"error": {
			"code": "DATABASE_UNAVAILABLE",
			"message": "Service temporarily unavailable. Please retry.",
			"request_id": response.headers["x-request-id"],
			"retryable": True,
		}
	}
	assert "sensitive-database-detail" not in response.text


async def test_liveness_never_uses_database(app: FastAPI, client: AsyncClient) -> None:
	dependency = Mock(side_effect=AssertionError("Database dependency must not run"))
	app.dependency_overrides[get_session] = dependency
	response = await client.get("/api/v1/health/live")
	assert response.status_code == 200
	assert response.json() == {"status": "ok"}
	dependency.assert_not_called()
