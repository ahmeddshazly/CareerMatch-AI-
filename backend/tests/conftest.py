from collections.abc import AsyncIterator

import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient
from pydantic import SecretStr

from app.core.config import Settings
from app.main import create_app


@pytest.fixture
def settings() -> Settings:
	# Synthetic credential only; unit tests never connect to a real database.
	return Settings(_env_file=None, app_env="test", db_password=SecretStr("unit-test-only"))


@pytest.fixture
def anyio_backend() -> str:
	return "asyncio"


@pytest.fixture
def app(settings: Settings) -> FastAPI:
	return create_app(settings)


@pytest.fixture
async def client(app: FastAPI) -> AsyncIterator[AsyncClient]:
	async with app.router.lifespan_context(app):
		async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
			yield client
