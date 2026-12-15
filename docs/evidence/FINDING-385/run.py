"""Replay the registered PR129 integration comparison using invented inputs only.

Run from repo root: PYTHONPATH=backend backend/.venv/bin/python this_file OUTPUT_DIR
Output must be new. This never imports or reads a production data file.
"""

import contextlib
import gzip
import importlib.util
import io
import json
import math
import socket
import subprocess
import sys
from datetime import UTC, date, datetime, timedelta
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from zoneinfo import ZoneInfo

from app.data.normalizers.ohlcv import RawBar
from app.data.sources.yfinance import YFinanceAdapter
from app.research.dataset import fetch_research_dataset
from app.research.lab.paper import (
    JsonFilePaperPortfolio,
    PaperPosition,
    evaluate_forward,
)

ROOT = Path.cwd()
REVISED = "ec9555345b0783dd7051d2791ef5192f47c81de4"
FORMER = "8d672d625b69b7372b904182a9608a8273a3283a"
SESSION = date(2026, 12, 14)
NOW = datetime(2026, 12, 15, 15, tzinfo=UTC)
FREEZE = datetime(2026, 12, 1, 12, tzinfo=UTC)
WITNESS = date(2026, 12, 8)
NY = ZoneInfo("America/New_York")


def git(root, *args):
    return subprocess.run(
        ["git", "-C", str(root), *args], check=True, capture_output=True
    ).stdout


def deny(*args, **kwargs):
    raise AssertionError("offline evaluation attempted network access")


def curve(position):
    return {
        p.timestamp.astimezone(NY).date().isoformat(): (
            p.strategy_equity,
            p.buy_and_hold_equity,
        )
        for p in position.score.forward_equity
    }


def main(output):
    output.mkdir()
    labels = []
    day = SESSION
    while len(labels) < 60:
        if day.weekday() < 5:
            labels.append(day)
        day -= timedelta(days=1)
    labels.reverse()
    artifacts = {}
    results = []
    source_hashes = {}
    with TemporaryDirectory(prefix="qf-385-") as temporary:
        scratch = Path(temporary)
        for case in ("preserved", "lost", "inserted", "repriced", "legacy"):
            requests = []

            def source(baseline, case=case, requests=requests):
                def download(symbol, start, end):
                    assert symbol == "QATEST"
                    requests.append(
                        [baseline, symbol, start.isoformat(), end.isoformat()]
                    )
                    bars = []
                    for i, label in enumerate(labels):
                        if baseline and label > date(2026, 12, 11):
                            continue
                        if label == WITNESS and (
                            (baseline and case == "inserted")
                            or (not baseline and case == "lost")
                        ):
                            continue
                        stamp = datetime.combine(
                            label, datetime.min.time(), NY
                        ).astimezone(UTC)
                        if not start <= stamp < end:
                            continue
                        value = 100 + 0.1 * i + 0.2 * math.sin(i)
                        factor = (
                            1.02
                            if not baseline and case == "repriced" and label == WITNESS
                            else 1
                        )
                        bars.append(
                            RawBar(
                                timestamp=stamp,
                                open=value * factor,
                                high=(value + 1) * factor,
                                low=(value - 1) * factor,
                                close=value * factor,
                                adj_close=value * factor,
                                volume=1000,
                            )
                        )
                    return bars

                return YFinanceAdapter(downloader=download)

            with (
                patch.object(socket.socket, "connect", deny),
                patch.object(socket, "create_connection", deny),
            ):
                position = PaperPosition(
                    symbol="QATEST",
                    strategy_name="sma",
                    parameters={"fast": 2, "slow": 5},
                    frozen_at=FREEZE,
                )
                baseline = fetch_research_dataset(
                    source(True),
                    "QATEST",
                    datetime(2005, 1, 1, tzinfo=UTC),
                    datetime(2026, 12, 12, 5, tzinfo=UTC),
                    git_commit_hash=REVISED,
                )
                score = evaluate_forward(position, baseline)
                if case == "legacy":
                    score = type(score).model_validate(
                        score.model_dump() | {"forward_equity": []}
                    )
                before = PaperPosition.model_validate(
                    position.model_dump() | {"score": score}
                )
                versions = {}
                curves = []
                for name, revision in (("former", FORMER), ("revised", REVISED)):
                    module_name = "app.research.lab.paper_observation"
                    for target, filename in (
                        (module_name, "app/research/lab/paper_observation.py"),
                        ("qf_observe_" + name, "scripts/paper_observe.py"),
                    ):
                        content = git(ROOT, "show", f"{revision}:backend/{filename}")
                        source_hashes[f"{revision}:{filename}"] = sha256(
                            content
                        ).hexdigest()
                        file = scratch / (target.replace(".", "_") + ".py")
                        file.write_bytes(content)
                        spec = importlib.util.spec_from_file_location(target, file)
                        module = importlib.util.module_from_spec(spec)
                        sys.modules[target] = module
                        spec.loader.exec_module(module)
                    checkout = scratch / f"{case}-{name}"
                    (checkout / "data" / "research_pool").mkdir(parents=True)
                    book = checkout / "data" / "paper_portfolio.json"
                    JsonFilePaperPortfolio(book).save([before])
                    original = book.read_bytes()
                    git(checkout, "init", "-q")
                    git(checkout, "add", "data/paper_portfolio.json")
                    git(
                        checkout,
                        "-c",
                        "user.name=Synthetic fixture",
                        "-c",
                        "user.email=fixture@example.invalid",
                        "commit",
                        "-qm",
                        "invented book",
                        "-m",
                        "Paper-Attempt: 1/1",
                    )
                    destination = scratch / f"result-{case}-{name}"
                    stdout = io.StringIO()
                    with contextlib.redirect_stdout(stdout):
                        shown = module.observe(
                            SESSION,
                            destination,
                            adapter=source(False),
                            clock=lambda: NOW,
                            root=checkout,
                        )
                    receipt = json.loads((destination / "receipt.json").read_text())
                    after = JsonFilePaperPortfolio(
                        destination / "book_after.json"
                    ).positions()[0]
                    old_curve, new_curve = curve(before), curve(after)
                    curves.append(new_curve)
                    missing = sorted(set(old_curve) - set(new_curve))
                    inserted = sorted(
                        d
                        for d in set(new_curve) - set(old_curve)
                        if old_curve and d < max(old_curve)
                    )
                    revised_values = sum(
                        not all(
                            math.isclose(a, b, rel_tol=1e-9)
                            for a, b in zip(old_curve[d], new_curve[d], strict=True)
                        )
                        for d in set(old_curve) & set(new_curve)
                    )
                    history = (
                        "unverified"
                        if case == "legacy"
                        else "lost"
                        if missing
                        else "preserved"
                    )
                    binding = (
                        receipt["book_sha256"] == sha256(original).hexdigest()
                        and receipt["result_sha256"]
                        == sha256(
                            (destination / "book_after.json").read_bytes()
                        ).hexdigest()
                        and book.read_bytes() == original
                        and git(checkout, "status", "--porcelain") == b""
                        and all(
                            item["sha256"]
                            == sha256(
                                (destination / item["file"]).read_bytes()
                            ).hexdigest()
                            for item in receipt["inputs"]
                        )
                    )
                    assert before.model_dump(exclude={"score"}) == after.model_dump(
                        exclude={"score"}
                    )
                    row = receipt["rows"][0]
                    assert len(receipt["rows"]) == 1 and row["symbol"] == "QATEST"
                    oracle_match = True
                    if name == "revised":
                        oracle_match = (
                            row["missing_sessions"] == missing
                            and row["inserted_sessions"] == inserted
                            and row["revised_sessions"] == revised_values
                            and row["history"] == history
                            and row["source_reached"]
                            == (receipt["inputs"][0]["last_session"] == str(SESSION))
                            and (row["measurement"] == "measured")
                            == (
                                str(SESSION) in new_curve
                                and after.score != before.score
                            )
                        )
                    versions[name] = {
                        "shown": shown,
                        "row": row,
                        "binding_pass": binding,
                        "oracle_match": oracle_match,
                        "session_sequence": receipt.get("session_sequence"),
                        "vendor_finality": receipt.get("vendor_finality"),
                    }
                    artifacts[f"{case}/{name}"] = {
                        "stdout": stdout.getvalue(),
                        "files": {
                            p.name: p.read_text() for p in sorted(destination.iterdir())
                        },
                    }
                assert len(requests) == 3
                results.append(
                    dict(
                        case=case,
                        **versions,
                        curves_equal_between_versions=curves[0] == curves[1],
                        requests=requests,
                    )
                )
    imported = {}
    for key, module in list(sys.modules.items()):
        file = getattr(module, "__file__", None)
        if (
            key.startswith("app.")
            and file
            and Path(file).is_relative_to(ROOT / "backend")
        ):
            relative = Path(file).relative_to(ROOT).as_posix()
            content = Path(file).read_bytes()
            assert content == git(ROOT, "show", f"{REVISED}:{relative}"), relative
            imported[relative] = sha256(content).hexdigest()
    artifact_bytes = json.dumps(
        artifacts, sort_keys=True, separators=(",", ":")
    ).encode()
    (output / "synthetic-artifacts.json.gz").write_bytes(
        gzip.compress(artifact_bytes, mtime=0)
    )
    result = {
        "economic_trials": 0,
        "cases": results,
        "source_hashes": source_hashes,
        "shared_modules_match_candidate": imported,
        "shared_runtime_revision": git(ROOT, "rev-parse", "HEAD").decode().strip(),
        "fixture_revision_qualification": "Receipt revisions identify synthetic fixture Git state, not runtime code",
        "artifact_sha256": sha256(
            (output / "synthetic-artifacts.json.gz").read_bytes()
        ).hexdigest(),
        "finished_at": datetime.now(UTC).isoformat(),
    }
    (output / "result.json").write_text(json.dumps(result, indent=2) + "\n")
    print(f"Executed {len(results)} fixed paired cases; result at {output}")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
