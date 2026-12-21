"""Remove the FUNDA_USER_AGENT token from logs and Allure results."""

from pathlib import Path

from helpers.config import FUNDA_UA_PATTERN, Settings


def _token() -> str | None:
    """Return the bare token: pytest shortens long values, so the text around it may be cut off."""
    secret = Settings().user_agent
    match = FUNDA_UA_PATTERN.search(secret.get_secret_value()) if secret else None
    return match["token"] if match else None


def redact_text(text: str) -> str:
    """Replace the token with ***."""
    token = _token()
    return text.replace(token, "***") if token else text


def redact_allure_results(directory: Path) -> None:
    """Replace the token with *** in every result and attachment."""
    if token := _token():
        for path in directory.glob("*"):
            path.write_bytes(path.read_bytes().replace(token.encode(), b"***"))
