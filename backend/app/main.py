from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from time import perf_counter
from uuid import uuid4

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import RequestResponseEndpoint
from starlette.responses import JSONResponse, Response

from app.api.health import router as health_router
from app.core.config import Settings, load_settings
from app.core.logging import configure_logging
from app.db.session import create_db_engine, create_session_factory


def create_app(settings: Settings | None = None) -> FastAPI:
	"""Compose a fresh application for the server or an isolated test."""
	settings = settings if settings is not None else load_settings()
	logger = configure_logging(settings.log_level)

	@asynccontextmanager
	async def lifespan(app: FastAPI) -> AsyncGenerator[None]:
		engine = create_db_engine(settings)
		app.state.session_factory = create_session_factory(engine)
		try:
			yield
		finally:
			engine.dispose()

	app = FastAPI(title="CareerMatch AI", version="0.1.0", lifespan=lifespan)
	app.add_middleware(
		CORSMiddleware,
		allow_origins=settings.cors_origins,
		allow_methods=["GET"],
		allow_headers=["Accept"],
		expose_headers=["X-Request-ID"],
		allow_credentials=False,
	)

	@app.middleware("http")
	async def request_metadata(request: Request, call_next: RequestResponseEndpoint) -> Response:
		request.state.request_id = str(uuid4())
		started = perf_counter()
		try:
			response = await call_next(request)
		except Exception:
			# Operational logs preserve failure status without confidential exception text.
			response = JSONResponse(
				status_code=500,
				content={
					"error": {
						"code": "INTERNAL_ERROR",
						"message": "An unexpected error occurred. Please retry.",
						"request_id": request.state.request_id,
						"retryable": False,
					}
				},
			)
		response.headers["X-Request-ID"] = request.state.request_id
		if request.url.path in {"/api/v1/health", "/api/v1/health/live"}:
			response.headers["Cache-Control"] = "no-store"
		logger.info(
			"http_request",
			extra={
				"request_id": request.state.request_id,
				"method": request.method,
				"route": getattr(request.scope.get("route"), "path", "unmatched"),
				"status": response.status_code,
				"duration_ms": round((perf_counter() - started) * 1000, 2),
			},
		)
		return response

	app.include_router(health_router, prefix="/api/v1")
	return app
