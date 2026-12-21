"""Typed runtime configuration loaded from environment variables and local .env."""

import re

from pydantic import AliasChoices, Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

_UUID_RE = r"[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}"
FUNDA_UA_PATTERN = re.compile(rf"Funda Interviewee/\d+(?:\.\d+)* \((?P<token>{_UUID_RE})\)")
_NIL_UUID = "00000000-0000-0000-0000-000000000000"


class _RedactedStr(str):
    """Usable as a plain string, but hidden in tracebacks, which end up in the public report."""

    __slots__ = ()

    def __repr__(self) -> str:
        return "'**********'"


class Settings(BaseSettings):
    """Framework settings loaded from env vars (and gitignored .env locally)."""

    model_config = SettingsConfigDict(
        env_prefix="FUNDA_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    base_url: str = "https://www.funda.nl"
    user_agent: SecretStr | None = None
    timeout_ms: int = Field(default=15_000, gt=0)
    locale: str = "nl-NL"
    viewport_width: int = Field(default=1440, gt=0)
    viewport_height: int = Field(default=900, gt=0)
    log_level: str = Field(
        default="INFO",
        validation_alias=AliasChoices("LOG_LEVEL", "FUNDA_LOG_LEVEL"),
    )

    def require_user_agent(self) -> str:
        """Return the validated robot-detection bypass User-Agent or fail fast."""
        if self.user_agent is None:
            raise RuntimeError(
                "FUNDA_USER_AGENT is not set. Add it to your local .env (gitignored) "
                "or pass it as an environment variable / GitHub Actions secret."
            )

        value = self.user_agent.get_secret_value().strip()
        if not FUNDA_UA_PATTERN.fullmatch(value) or _NIL_UUID in value:
            raise RuntimeError(
                "FUNDA_USER_AGENT has an invalid format. Expected "
                "'Funda Interviewee/<version> (<uuid>)' with a real non-nil UUID."
            )
        return _RedactedStr(value)
