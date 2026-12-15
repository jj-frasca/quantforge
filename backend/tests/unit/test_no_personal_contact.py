"""Code sent to or read by outside services must not carry a personal address."""

import re
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[2]
PERSONAL = re.compile(r"[\w.+-]+@(?:gmail|icloud|yahoo|outlook|hotmail)\.com", re.IGNORECASE)


def test_backend_python_has_no_personal_email() -> None:
    offenders = [
        str(path.relative_to(BACKEND))
        for folder in ("app", "scripts", "tests")
        for path in sorted((BACKEND / folder).rglob("*.py"))
        if PERSONAL.search(path.read_text(encoding="utf-8"))
    ]
    assert offenders == []
