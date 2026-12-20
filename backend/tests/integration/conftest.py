import os
from collections.abc import Iterator

import pytest
from pydantic import SecretStr
from sqlalchemy import Engine

from app.core.config import Settings
from app.db.session import create_db_engine


@pytest.fixture(scope="session")
def db_settings() -> Settings:
	name = os.environ.get("TEST_DB_NAME", "")
	if not name or not os.environ.get("TEST_DB_PASSWORD"):
		pytest.fail("Set TEST_DB_NAME and TEST_DB_PASSWORD for a disposable database.")
	if not name.endswith("_test"):
		pytest.fail("TEST_DB_NAME must end in _test; never run against development data.")
	return Settings(
		_env_file=None,
		app_env="test",
		db_name=name,
		db_host=os.environ.get("TEST_DB_HOST", "127.0.0.1"),
		db_port=int(os.environ.get("TEST_DB_PORT", "5432")),
		db_user="careermatch",
		db_password=SecretStr(os.environ["TEST_DB_PASSWORD"]),
	)


@pytest.fixture
def engine(db_settings: Settings) -> Iterator[Engine]:
	engine = create_db_engine(db_settings)
	yield engine
	engine.dispose()
