import pytest
from alembic import command
from alembic.config import Config
from alembic.script import ScriptDirectory
from sqlalchemy import Engine, inspect, text

from app.core.config import Settings


def test_baseline_upgrade_downgrade_and_model_drift(
	engine: Engine,
	db_settings: Settings,
	monkeypatch: pytest.MonkeyPatch,
) -> None:
	for key in ("db_host", "db_port", "db_name", "db_user"):
		monkeypatch.setenv(key.upper(), str(getattr(db_settings, key)))
	monkeypatch.setenv("DB_PASSWORD", db_settings.db_password.get_secret_value())
	config = Config("alembic.ini")
	scripts = ScriptDirectory.from_config(config)
	assert scripts.get_heads() == ["0001_foundation"]
	command.upgrade(config, "head")
	command.upgrade(config, "head")
	command.check(config)
	command.downgrade(config, "base")
	with engine.connect() as connection:
		assert connection.scalar(text("SELECT count(*) FROM careermatch.alembic_version")) == 0
	command.upgrade(config, "head")
	with engine.connect() as connection:
		assert (
			connection.scalar(text("SELECT version_num FROM careermatch.alembic_version"))
			== "0001_foundation"
		)
		assert inspect(connection).get_table_names(schema="careermatch") == ["alembic_version"]
