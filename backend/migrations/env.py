from collections.abc import MutableMapping
from typing import Literal

from alembic import context

from app.core.config import load_settings
from app.db.base import Base
from app.db.session import create_db_engine

target_metadata = Base.metadata


def include_name(
	name: str | None,
	type_: Literal[
		"check_constraint",
		"column",
		"foreign_key_constraint",
		"index",
		"schema",
		"table",
		"unique_constraint",
	],
	parent_names: MutableMapping[
		Literal["schema_name", "schema_qualified_table_name", "table_name"], str | None
	],
) -> bool:
	# Inspect only our explicitly named schema, never unrelated database objects.
	return name == "careermatch" if type_ == "schema" else True


def run_migrations() -> None:
	settings = load_settings()
	common = {
		"target_metadata": target_metadata,
		"version_table_schema": "careermatch",
		"compare_type": True,
		"include_schemas": True,
		"include_name": include_name,
	}
	if context.is_offline_mode():
		context.configure(
			url=settings.database_url,
			literal_binds=True,
			dialect_opts={"paramstyle": "named"},
			**common,
		)
		with context.begin_transaction():
			context.run_migrations()
	else:
		# A stable default schema avoids reflecting careermatch objects twice
		# (as both implicit/default and explicitly schema-qualified tables).
		engine = create_db_engine(settings, search_path="public")
		try:
			with engine.connect() as connection:
				context.configure(connection=connection, **common)
				with context.begin_transaction():
					context.run_migrations()
		finally:
			engine.dispose()


run_migrations()
