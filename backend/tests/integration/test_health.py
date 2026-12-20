import socket
from time import perf_counter

import pytest
from httpx import ASGITransport, AsyncClient

from app.core.config import Settings
from app.main import create_app

pytestmark = pytest.mark.anyio


async def test_readiness_uses_real_database(db_settings: Settings) -> None:
	app = create_app(db_settings)
	async with app.router.lifespan_context(app):
		async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
			response = await client.get("/api/v1/health")
	assert response.status_code == 200
	assert response.json() == {"status": "ok"}


async def test_unavailable_database_is_bounded(db_settings: Settings) -> None:
	# Reserve an unused port without listening: no accidental connection to a real DB.
	with socket.socket() as reserved:
		reserved.bind(("127.0.0.1", 0))
		settings = db_settings.model_copy(
			update={"db_host": "127.0.0.1", "db_port": reserved.getsockname()[1]}
		)
		app = create_app(settings)
		async with app.router.lifespan_context(app):
			async with AsyncClient(
				transport=ASGITransport(app=app), base_url="http://test"
			) as client:
				started = perf_counter()
				response = await client.get("/api/v1/health")
				assert perf_counter() - started < 10
				assert response.status_code == 503
				assert (await client.get("/api/v1/health/live")).status_code == 200
