from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session
from starlette.responses import JSONResponse

from app.db.session import get_session

router = APIRouter(tags=["operations"])


class HealthResponse(BaseModel):
	status: Literal["ok"] = "ok"


class ErrorDetail(BaseModel):
	code: str
	message: str
	request_id: str
	retryable: bool


class ErrorResponse(BaseModel):
	error: ErrorDetail


@router.get(
	"/health",
	response_model=HealthResponse,
	responses={503: {"model": ErrorResponse}},
	operation_id="get_readiness",
)
def readiness(
	request: Request, session: Annotated[Session, Depends(get_session)]
) -> HealthResponse | JSONResponse:
	try:
		session.execute(text("SELECT 1"))
	except SQLAlchemyError:
		error = ErrorResponse(
			error=ErrorDetail(
				code="DATABASE_UNAVAILABLE",
				message="Service temporarily unavailable. Please retry.",
				request_id=request.state.request_id,
				retryable=True,
			)
		)
		return JSONResponse(status_code=503, content=error.model_dump())
	return HealthResponse()


@router.get("/health/live", response_model=HealthResponse, operation_id="get_liveness")
def liveness() -> HealthResponse:
	return HealthResponse()
