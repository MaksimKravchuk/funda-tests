"""Fast offline checks for framework configuration and security guards."""

from pathlib import Path

import pytest

from helpers.config import Settings

_DUMMY_UUID = "-".join(("11111111", "2222", "4333", "8444", "555555555555"))
_DUMMY_UA = f"Funda Interviewee/1.0.0 ({_DUMMY_UUID})"


def test_user_agent_is_masked_in_repr(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("FUNDA_USER_AGENT", _DUMMY_UA)

    cfg = Settings()

    assert _DUMMY_UA not in repr(cfg)
    assert _DUMMY_UUID not in repr(cfg)
    assert cfg.require_user_agent() == _DUMMY_UA


@pytest.mark.parametrize(
    "raw_value",
    [
        None,
        "",
        "   ",
        "Mozilla/5.0",
        "Funda Interviewee/1.0.0 (<replace-with-your-secret-uuid>)",
        "Funda Interviewee/1.0.0 (not-a-uuid)",
        "Funda Interviewee/1.0.0 (" + "00000000-0000-0000-0000-000000000000)",
    ],
)
def test_require_user_agent_rejects_missing_or_invalid_format(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    raw_value: str | None,
) -> None:
    monkeypatch.chdir(tmp_path)
    if raw_value is None:
        monkeypatch.delenv("FUNDA_USER_AGENT", raising=False)
    else:
        monkeypatch.setenv("FUNDA_USER_AGENT", raw_value)

    cfg = Settings()

    with pytest.raises(RuntimeError, match="FUNDA_USER_AGENT") as exc_info:
        cfg.require_user_agent()

    if raw_value and raw_value.strip():
        assert raw_value.strip() not in str(exc_info.value)
