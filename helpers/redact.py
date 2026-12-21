"""Remove the FUNDA_USER_AGENT token from logs and test artifacts."""

import re
import zipfile
from pathlib import Path

# Loose separators also catch URL-encoded copies, e.g. in analytics requests inside a trace.
_TOKEN_RE = re.compile(
    rb"(Funda.{1,3}Interviewee.{1,30}?)[0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}"
)


def _redact(data: bytes) -> bytes:
    return _TOKEN_RE.sub(rb"\1***", data)


def redact_text(text: str) -> str:
    """Return text with the token replaced by ***."""
    return _redact(text.encode()).decode()


def redact_files(root: Path) -> None:
    """Redact every file under root in place, including files inside zips (Playwright traces)."""
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        if zipfile.is_zipfile(path):
            _redact_zip(path)
        elif (data := path.read_bytes()) != (clean := _redact(data)):
            path.write_bytes(clean)


def _redact_zip(path: Path) -> None:
    clean_path = path.with_suffix(".redacted")
    with (
        zipfile.ZipFile(path) as source,
        zipfile.ZipFile(clean_path, "w", zipfile.ZIP_DEFLATED) as target,
    ):
        for entry in source.infolist():
            target.writestr(entry, _redact(source.read(entry)))
    clean_path.replace(path)
