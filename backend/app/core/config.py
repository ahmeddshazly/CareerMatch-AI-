from typing import Literal
from urllib.parse import urlsplit

from pydantic import Field, SecretStr, ValidationError, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict, SettingsError
from sqlalchemy import URL


class Settings(BaseSettings):
	model_config = SettingsConfigDict(
		env_file=".env",
		env_file_encoding="utf-8",
		extra="forbid",
		hide_input_in_errors=True,
		frozen=True,
	)

	app_env: Literal["development", "test", "production"] = "development"
	db_host: str = Field(default="127.0.0.1", min_length=1)
	db_port: int = Field(default=5432, ge=1, le=65535)
	db_name: str = Field(default="careermatch", min_length=1)
	db_user: str = Field(default="careermatch", min_length=1)
	db_password: SecretStr
	db_connect_timeout_seconds: int = Field(default=2, ge=2, le=10)
	db_pool_timeout_seconds: int = Field(default=2, ge=1, le=10)
	db_statement_timeout_ms: int = Field(default=2000, ge=100, le=10000)
	cors_origins: list[str] = ["http://localhost:3000", "http://127.0.0.1:3000"]
	log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"

	@field_validator("db_password")
	@classmethod
	def require_local_password(cls, value: SecretStr) -> SecretStr:
		if not value.get_secret_value().strip() or value.get_secret_value() == "replace-me":
			raise ValueError(
				"Set DB_PASSWORD to a nonempty local password; replace the example placeholder."
			)
		return value

	@field_validator("cors_origins")
	@classmethod
	def validate_origins(cls, origins: list[str]) -> list[str]:
		result = []
		for origin in origins:
			parsed = urlsplit(origin)
			if (
				parsed.scheme not in {"http", "https"}
				or not parsed.hostname
				or parsed.username
				or parsed.password
				or parsed.path not in {"", "/"}
				or parsed.query
				or parsed.fragment
				or "*" in origin
			):
				raise ValueError(
					"CORS_ORIGINS must contain explicit HTTP(S) origins "
					"without credentials, paths or wildcards."
				)
			# Accessing port also validates invalid/non-numeric port syntax.
			if parsed.port == 0:
				raise ValueError("Origin port must be positive.")
			result.append(origin.rstrip("/"))
		return result

	@property
	def database_url(self) -> URL:
		return URL.create(
			"postgresql+psycopg",
			username=self.db_user,
			password=self.db_password.get_secret_value(),
			host=self.db_host,
			port=self.db_port,
			database=self.db_name,
		)


def load_settings() -> Settings:
	try:
		return Settings()
	except ValidationError as error:
		fields = ", ".join(
			sorted({str(item["loc"][0]).upper() for item in error.errors() if item["loc"]})
		)
		raise RuntimeError(
			f"Invalid configuration: {fields}. Check backend/.env.example; "
			"replace placeholders. Values are omitted."
		) from None
	except SettingsError:
		raise RuntimeError(
			"Invalid environment configuration. Check backend/.env.example "
			"and JSON syntax for CORS_ORIGINS. Values are omitted."
		) from None
