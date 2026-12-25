"""One-batch, read-only ADR465 receipt parser. No aggregate retry denominator."""

import re

CATEGORIES = (
    "screened_pass",
    "screened_fail",
    "independently_verified_inapplicable",
    "unavailable",
    "unknown",
    "not_reached",
)
KEYS = ("requested_unique", "provider_invocations", "returned_experiments") + CATEGORIES


def parse_passes(text, shard, requested):
    text = re.sub(r"\x1b\[[0-9;]*m", "", text)
    rows = []
    for line in text.splitlines():
        banner = re.search(r"=== shard (\d+) attempt (\d+) ===", line)
        if banner:
            assert int(banner[1]) == shard
            number = int(banner[2])
            assert number == len(rows) + 1
            rows.append(
                {"shard": shard, "pass": number, "coverage": None, "summary": None}
            )
        elif "Fundamentals coverage: " in line:
            assert rows and rows[-1]["coverage"] is None
            payload = line.split("Fundamentals coverage: ", 1)[1]
            parts = [part.split("=") for part in payload.split(", ")]
            assert [p[0] for p in parts] == list(KEYS)
            assert all(re.fullmatch(r"0|[1-9][0-9]*", p[1]) for p in parts)
            coverage = {key: int(value) for key, value in parts}
            assert coverage["requested_unique"] == requested
            assert (
                coverage["provider_invocations"] == requested - coverage["not_reached"]
            )
            assert sum(coverage[k] for k in CATEGORIES) == requested
            assert coverage["independently_verified_inapplicable"] == 0
            assert coverage["returned_experiments"] <= requested
            assert (
                coverage["screened_pass"] + coverage["screened_fail"]
                <= coverage["returned_experiments"]
            )
            rows[-1]["coverage"] = coverage
        else:
            summary = re.search(
                r"shard (\d+): (\d+) experiments, (\d+) graduate\(s\), (\d+) error\(s\), yield (\d+)% -> (.*)",
                line,
            )
            if summary:
                assert rows and rows[-1]["summary"] is None
                assert int(summary[1]) == shard
                value = dict(
                    zip(
                        (
                            "returned_experiments",
                            "graduates",
                            "errors",
                            "rounded_yield",
                        ),
                        map(int, summary.group(2, 3, 4, 5)),
                    )
                )
                assert value["returned_experiments"] + value["errors"] == requested
                assert rows[-1]["coverage"] is not None
                assert (
                    value["returned_experiments"]
                    == rows[-1]["coverage"]["returned_experiments"]
                )
                assert value["graduates"] <= value["returned_experiments"]
                expected = format(value["returned_experiments"] / requested, ".0%")
                assert str(value["rounded_yield"]) + "%" == expected
                rows[-1]["summary"] = value
    return rows
