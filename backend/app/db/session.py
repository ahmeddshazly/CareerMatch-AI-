from collections.abc import Generator, Iterator
from contextlib import contextmanager
from typing import Literal

from fastapi import Request
from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import Settings


def create_db_engine(
	settings: Settings, *, search_path: Literal["careermatch", "public"] = "careermatch"
) -> Engine:
	# create_engine is lazy: importing/constructing the app does not open a socket.
	return create_engine(
		settings.database_url,
		pool_size=5,
		max_overflow=0,
		pool_timeout=settings.db_pool_timeout_seconds,
		pool_pre_ping=True,
		hide_parameters=True,
		connect_args={
			"connect_timeout": settings.db_connect_timeout_seconds,
			"options": (
				f"-c statement_timeout={settings.db_statement_timeout_ms} "
				f"-c search_path={search_path}"
			),
		},
	)


def create_session_factory(engine: Engine) -> sessionmaker[Session]:
	return sessionmaker(bind=engine, expire_on_commit=False)


@contextmanager
def session_scope(factory: sessionmaker[Session]) -> Generator[Session]:
	# Closing rolls back any uncommitted transaction, including exceptional exits.
	# Callers use `with session.begin()` when an operation should commit atomically.
	with factory() as session:
		yield session


def get_session(request: Request) -> Iterator[Session]:
	factory: sessionmaker[Session] = request.app.state.session_factory
	with session_scope(factory) as session:
		yield session
