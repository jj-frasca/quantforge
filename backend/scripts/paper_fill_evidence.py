"""Inspect one retained paper acknowledgment and optional normalized activity receipt.

Usage: python scripts/paper_fill_evidence.py ACK.json [ACTIVITY.json]
The output describes fills in the supplied window. Receipt hashes bind input bytes;
source authenticity and the terminal-page attestation depend on the receipt producer.
See the synthetic examples in tests/unit/test_paper_fill_evidence_cli.py.
"""

import argparse
import hashlib
import json
import re
from datetime import UTC, datetime
from decimal import Decimal, Inexact, localcontext
from pathlib import Path
from typing import Any


def require(condition: object, message: str) -> None:
    if not condition:
        raise ValueError(message)


def unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    value = dict(pairs)
    require(len(value) == len(pairs), "duplicate JSON field")
    return value


def load(path: Path) -> tuple[dict[str, Any], str]:
    raw = path.read_bytes()
    return json.loads(raw, object_pairs_hook=unique_object), hashlib.sha256(raw).hexdigest()


def token(value: str) -> str:
    require(isinstance(value, str) and value and value.strip() == value, "invalid identifier")
    return value


_TIMESTAMP = re.compile(
    r"([0-9]{4}-[0-9]{2}-[0-9]{2})[Tt]([0-9]{2}:[0-9]{2}:[0-9]{2})"
    r"(?:\.([0-9]{1,9}))?([Zz]|[+-](?:[01][0-9]|2[0-3]):[0-5][0-9])"
)


def instant(value: str) -> int:
    """Return integer nanoseconds relative to 1970-01-01T00:00:00Z."""
    match = _TIMESTAMP.fullmatch(value)
    if match is None:
        raise ValueError("expected RFC3339 timestamp with up to nine fractional digits")
    day, clock, fraction, offset = match.groups()
    require(offset != "-00:00", "unknown UTC offset")
    local = datetime.fromisoformat(f"{day}T{clock}")
    delta = local - datetime.fromtimestamp(0, UTC).replace(tzinfo=None)
    seconds = delta.days * 86400 + delta.seconds
    if offset.upper() != "Z":
        minutes = int(offset[1:3]) * 60 + int(offset[4:])
        seconds -= (1 if offset[0] == "+" else -1) * minutes * 60
    return seconds * 1_000_000_000 + int((fraction or "").ljust(9, "0"))


def amount(value: str) -> Decimal:
    require(
        isinstance(value, str) and re.fullmatch(r"[0-9]{1,24}(\.[0-9]{1,18})?", value),
        "expected bounded decimal string",
    )
    number = Decimal(value)
    require(number > 0, "expected positive quantity or price")
    return number


def report(ack_file: Path, activity_file: Path | None) -> dict[str, Any]:
    ack, digest = load(ack_file)
    require(ack["schema"] == "paper-ack-v1", "expected paper acknowledgment")
    origin = ack["source"]
    for field in ("run_id", "attempt", "paper_scope"):
        token(origin[field])
    require(re.fullmatch("[0-9a-f]{40}", origin["checkout_sha"]), "invalid checkout SHA")
    start = instant(origin["started_at"])
    require(start <= instant(ack["observed_at"]), "ack observation predates run")
    for field in ("order_id", "symbol", "status"):
        token(ack[field])
    require(ack["side"] in ("buy", "sell"), "invalid side")
    requested = amount(ack["qty"])
    result: dict[str, Any] = {
        "ack_sha256": digest,
        "source": origin,
        "order_id": ack["order_id"],
        "ack_observed_at": ack["observed_at"],
        "acknowledgment_status": ack["status"],
        "symbol": ack["symbol"],
        "side": ack["side"],
        "requested_qty": ack["qty"],
        "activity_sha256": None,
        "pagination": "incomplete",
        "observed_qty": None,
        "fills": [],
        "duplicate_count": 0,
        "current_holdings": "unknown",
    }
    if activity_file is None:
        return result
    bundle, activity_digest = load(activity_file)
    require(
        bundle["schema"] == "paper-fill-pages-v1"
        and bundle["ack_sha256"] == digest
        and bundle["paper_scope"] == origin["paper_scope"],
        "receipt provenance mismatch",
    )
    cutoff = instant(bundle["through"])
    require(start <= cutoff, "invalid query interval")
    result.update(activity_sha256=activity_digest, through=bundle["through"])
    seen: dict[str, tuple[int, Decimal, Decimal]] = {}
    cursor = None
    previous_read = cutoff
    used: set[str | None] = set()
    pages = bundle["pages"]
    require(isinstance(pages, list), "expected ordered pages")
    for index, page in enumerate(pages):
        require(page["cursor"] == cursor and cursor not in used, "broken pagination chain")
        used.add(cursor)
        observed = instant(page["observed_at"])
        require(observed >= previous_read, "invalid page observation time")
        previous_read = observed
        rows = page["activities"]
        require(isinstance(rows, list), "expected activity list")
        for event in rows:
            key = token(event["id"])
            require(event["activity_type"] == "FILL", "unexpected activity type")
            for field in ("order_id", "symbol", "side"):
                require(event[field] == ack[field], "order identity mismatch: " + field)
            transaction = instant(event["transaction_time"])
            require(start <= transaction <= cutoff, "execution outside query interval")
            quantity, price = amount(event["qty"]), amount(event["price"])
            signature = (transaction, quantity, price)
            if key in seen:
                require(seen[key] == signature, "conflicting activity ID")
                result["duplicate_count"] += 1
                continue
            seen[key] = signature
            result["fills"].append(
                {
                    "id": key,
                    "transaction_time": event["transaction_time"],
                    "observed_at": page["observed_at"],
                    "qty": str(quantity),
                    "price": str(price),
                }
            )
        # Normalized receipt records the upstream continuation, even for filtered-empty pages.
        if "next_cursor" not in page:
            require(index == len(pages) - 1, "missing intermediate cursor")
            break
        cursor = page["next_cursor"]
        if cursor is None:
            require(index == len(pages) - 1, "pages after terminal cursor")
            if page.get("exhaustion_verified") is True:
                result["pagination"] = "complete_for_declared_window"
        else:
            token(cursor)
            require(cursor not in used, "repeated cursor")
    with localcontext() as ctx:
        ctx.prec = 64
        ctx.traps[Inexact] = True
        total = sum((values[1] for values in seen.values()), Decimal(0))
    require(total <= requested, "observed quantity exceeds requested quantity")
    if seen or result["pagination"] == "complete_for_declared_window":
        result["observed_qty"] = str(total)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ack", type=Path)
    parser.add_argument("activity", type=Path, nargs="?")
    args = parser.parse_args()
    try:
        print(json.dumps(report(args.ack, args.activity), indent=2))
    except (ValueError, KeyError, TypeError, ArithmeticError, OSError) as error:
        parser.exit(2, f"Invalid receipt: {error}\n")
