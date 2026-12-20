"""Unit tests for custom framework AST lint rules and secret scanner."""

from pathlib import Path

import pytest

from helpers.lint import check_secrets, check_source

_POM_FILE = Path("pages/home.py")
_TEST_FILE = Path("tests/smoke/test_home.py")
_DUMMY_UUID = "-".join(("aaaaaaaa", "bbbb", "4ccc", "8ddd", "eeeeeeeeeeee"))


@pytest.mark.parametrize(
    ("path", "source"),
    [
        (_TEST_FILE, "import time\ntime.sleep(1)\n"),
        (_TEST_FILE, "import time as t\nt.sleep(0.5)\n"),
        (_TEST_FILE, "from time import sleep\nsleep(2)\n"),
        (_TEST_FILE, "from time import sleep as pause\npause(1)\n"),
        (_TEST_FILE, "import asyncio\nasync def f():\n    await asyncio.sleep(1)\n"),
        (_TEST_FILE, "from asyncio import sleep\n"),
        (_TEST_FILE, "def f(page):\n    page.wait_for_timeout(1000)\n"),
        (_POM_FILE, "def f(self):\n    self.page.wait_for_timeout(500)\n"),
    ],
)
def test_no_sleep_rule_flags_sleeps_and_wait_for_timeout(path: Path, source: str) -> None:
    violations = check_source(source, path)

    assert violations
    assert all(v.code == "NO_SLEEP" for v in violations)


def test_no_assert_in_pom_flags_assert_and_allows_explicit_raise() -> None:
    bad = "def get_price(text: str) -> int:\n    assert text\n    return int(text)\n"
    good = (
        "def get_price(text: str) -> int:\n"
        "    if not text:\n"
        "        raise ValueError('Price is empty')\n"
        "    return int(text)\n"
    )

    assert [v.code for v in check_source(bad, _POM_FILE)] == ["NO_ASSERT_IN_POM"]
    assert check_source(good, _POM_FILE) == []


@pytest.mark.parametrize(
    "source",
    [
        "from playwright.sync_api import expect\n",
        "from playwright.sync_api import expect as check\ncheck(loc).to_be_visible()\n",
        "def verify(loc):\n    expect(loc).to_be_visible()\n",
        "def verify(pw, loc):\n    pw.expect(loc).to_be_visible()\n",
    ],
)
def test_no_expect_in_pom_flags_imports_and_calls(source: str) -> None:
    violations = check_source(source, _POM_FILE)

    assert violations
    assert all(v.code == "NO_EXPECT_IN_POM" for v in violations)


def test_tests_are_allowed_to_use_assert_and_expect() -> None:
    source = (
        "from playwright.sync_api import expect\n"
        "def test_example(page):\n"
        "    expect(page).to_have_title('Funda')\n"
        "    assert page.url.startswith('https://')\n"
    )

    assert check_source(source, _TEST_FILE) == []


@pytest.mark.parametrize(
    ("path", "content"),
    [
        (Path("README.md"), f"UA: Funda Interviewee/1.0.0 ({_DUMMY_UUID})\n"),
        (Path(".env.example"), f"FUNDA_USER_AGENT=Funda Interviewee/1.0.0 ({_DUMMY_UUID})\n"),
        (Path("helpers/config.py"), f'UA = "Funda Interviewee/2.1.0 ({_DUMMY_UUID})"\n'),
        (Path(".github/workflows/ci.yml"), f"FUNDA_USER_AGENT: {_DUMMY_UUID}\n"),
    ],
)
def test_secret_scanner_flags_hardcoded_funda_user_agent(path: Path, content: str) -> None:
    violations = check_secrets(content, path)

    assert [v.code for v in violations] == ["NO_HARDCODED_SECRET"]


def test_secret_scanner_allows_placeholder_in_env_example() -> None:
    content = "FUNDA_USER_AGENT=Funda Interviewee/1.0.0 (<replace-with-your-secret-uuid>)\n"

    assert check_secrets(content, Path(".env.example")) == []
