"""Validated runtime configuration loaded from environment variables."""

import os
from dataclasses import dataclass


class ConfigurationError(ValueError):
    pass


@dataclass(frozen=True, slots=True)
class Settings:
    host: str = "127.0.0.1"
    port: int = 8000
    database_path: str | None = None
    postgres_dsn: str | None = None
    log_level: str = "INFO"

    @classmethod
    def from_env(cls, environ: dict[str, str] | None = None) -> "Settings":
        env = os.environ if environ is None else environ
        host = env.get("PHARMA_HOST", "127.0.0.1").strip()
        if host != "127.0.0.1":
            raise ConfigurationError("PHARMA_HOST must be 127.0.0.1")
        raw_port = env.get("PHARMA_PORT", "8000")
        if not raw_port.isascii() or not raw_port.isdecimal():
            raise ConfigurationError("PHARMA_PORT must be an integer from 0 to 65535")
        try:
            port = int(raw_port)
        except ValueError as error:
            raise ConfigurationError(
                "PHARMA_PORT must be an integer from 0 to 65535"
            ) from error
        if not 0 <= port <= 65535:
            raise ConfigurationError("PHARMA_PORT must be an integer from 0 to 65535")
        level = env.get("PHARMA_LOG_LEVEL", "INFO").upper()
        if level not in {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}:
            raise ConfigurationError(
                "PHARMA_LOG_LEVEL must be DEBUG, INFO, WARNING, ERROR, or CRITICAL"
            )
        database = env.get("PHARMA_DATABASE") or None
        postgres_dsn = env.get("PHARMA_POSTGRES_DSN") or None
        if database is not None and not database.strip():
            raise ConfigurationError("PHARMA_DATABASE must not be blank")
        if postgres_dsn is not None and not postgres_dsn.strip():
            raise ConfigurationError("PHARMA_POSTGRES_DSN must not be blank")
        if database is not None:
            database = database.strip()
            if any(character in database for character in (chr(0), chr(13), chr(10))):
                raise ConfigurationError(
                    "PHARMA_DATABASE contains an invalid path character"
                )
        if postgres_dsn is not None:
            postgres_dsn = postgres_dsn.strip()
        return cls(
            host=host,
            port=port,
            database_path=database,
            postgres_dsn=postgres_dsn,
            log_level=level,
        )
