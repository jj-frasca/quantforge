"""Replay the synthetic witness against its reviewed Git source, without changing this tree."""

import os
import subprocess
import sys
import tempfile
from pathlib import Path

REVISION = "3ab8f9dcaed720afd67c6c4f66bae0e50c09ade1"
SOURCES = (
    "backend/app/data/total_returns.py",
    "backend/app/research/cross_sectional/adr480_inputs.py",
    "backend/app/research/cross_sectional/preregistered_account.py",
    "docs/adr/ADR-480-adr454-rule-on-month-end-returns.md",
    "docs/evidence/ADR-480/implementation.md",
    "backend/app/__init__.py",
    "backend/app/data/__init__.py",
    "backend/app/research/__init__.py",
    "backend/app/research/cross_sectional/__init__.py",
)

if __name__ == "__main__":
    repo = Path(__file__).resolve().parents[3]
    witness = Path(__file__).resolve().with_name("witness.py")
    with tempfile.TemporaryDirectory(prefix="qf-f389-code-replay-") as directory:
        root = Path(directory)
        for source in SOURCES:
            content = subprocess.check_output(
                ["git", "show", f"{REVISION}:{source}"], cwd=repo
            )
            target = root / source
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content)
        result = subprocess.run(
            [sys.executable, str(witness), *sys.argv[1:]],
            cwd=root,
            env={**os.environ, "PYTHONPATH": str(root / "backend")},
            check=False,
        )
    sys.exit(result.returncode)
