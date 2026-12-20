import pytest
from sqlalchemy import Engine, text
from sqlalchemy.exc import DBAPIError
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import QueuePool

from app.db.session import session_scope


def test_connection_and_role_boundaries(engine: Engine) -> None:
	with engine.connect() as connection:
		assert connection.scalar(text("SELECT 1")) == 1
		role = connection.execute(
			text(
				"SELECT rolsuper, rolcreatedb, rolcreaterole FROM pg_roles "
				"WHERE rolname = current_user"
			)
		).one()
		assert tuple(role) == (False, False, False)
		assert connection.scalar(text("SELECT current_schema()")) == "careermatch"
		assert connection.scalar(text("SELECT has_schema_privilege('public', 'CREATE')")) is False


def test_explicit_commit_rollback_and_session_cleanup(engine: Engine) -> None:
	# A disposable test-only table exercises transactions; always drop it afterward.
	with engine.connect() as connection:
		connection.execute(text("CREATE TABLE foundation_probe (value integer)"))
		connection.commit()
		factory = sessionmaker(bind=connection)
		try:
			with session_scope(factory) as session, session.begin():
				session.execute(text("INSERT INTO foundation_probe VALUES (1)"))
			with pytest.raises(RuntimeError, match="test rollback"):
				with session_scope(factory) as session, session.begin():
					session.execute(text("INSERT INTO foundation_probe VALUES (2)"))
					raise RuntimeError("test rollback")
			with session_scope(factory) as session:
				session.execute(text("INSERT INTO foundation_probe VALUES (3)"))
				# No commit: scope exit must roll this back.
			assert connection.scalars(text("SELECT value FROM foundation_probe")).all() == [1]
			connection.rollback()
		finally:
			connection.execute(text("DROP TABLE foundation_probe"))
			connection.commit()
	assert isinstance(engine.pool, QueuePool)
	assert engine.pool.checkedout() == 0


def test_statement_timeout_is_enforced(engine: Engine) -> None:
	with engine.connect() as connection:
		with pytest.raises(DBAPIError):
			connection.execute(text("SELECT pg_sleep(3)"))
