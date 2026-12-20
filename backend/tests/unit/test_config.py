from pathlib import Path

import pytest
from pydantic import SecretStr, ValidationError

from app.core.config import Settings, load_settings


def test_missing_secret_fails_with_safe_guidance(
	monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
	monkeypatch.chdir(tmp_path)
	monkeypatch.delenv("DB_PASSWORD", raising=False)
	with pytest.raises(RuntimeError, match="DB_PASSWORD"):
		load_settings()


@pytest.mark.parametrize("value", ["", " ", "replace-me"])
def test_placeholder_and_empty_secrets_rejected(value: str) -> None:
	with pytest.raises(ValidationError):
		Settings(_env_file=None, db_password=SecretStr(value))


def test_invalid_config_does_not_disclose_values(
	monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
	monkeypatch.chdir(tmp_path)
	monkeypatch.setenv("DB_PASSWORD", "synthetic-secret-marker")
	monkeypatch.setenv("DB_PORT", "sensitive-invalid-value")
	with pytest.raises(RuntimeError) as error:
		load_settings()
	assert "DB_PORT" in str(error.value)
	assert "sensitive-invalid-value" not in str(error.value)
	assert "synthetic-secret-marker" not in str(error.value)


def test_environment_overrides_dotenv(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
	path = tmp_path / ".env"
	path.write_text("DB_HOST=dotenv-host\nDB_PASSWORD=synthetic-local-password\n")
	monkeypatch.setenv("DB_HOST", "environment-host")
	settings = Settings(_env_file=path)
	assert settings.db_host == "environment-host"
	assert "synthetic-local-password" not in repr(settings)
	assert "synthetic-local-password" not in str(settings.database_url)


@pytest.mark.parametrize(
	"origin",
	[
		"*",
		"https://example.com/path",
		"https://user:pass@example.com",
		"file:///tmp",
		"http://example.com:0",
	],
)
def test_cors_requires_explicit_origins(origin: str) -> None:
	with pytest.raises(ValidationError):
		Settings(_env_file=None, db_password=SecretStr("unit-test-only"), cors_origins=[origin])


def test_invalid_json_config_is_sanitized(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
	monkeypatch.chdir(tmp_path)
	monkeypatch.setenv("CORS_ORIGINS", "synthetic-sensitive-invalid-json")
	with pytest.raises(RuntimeError) as error:
		load_settings()
	assert "CORS_ORIGINS" in str(error.value)
	assert "synthetic-sensitive-invalid-json" not in str(error.value)
