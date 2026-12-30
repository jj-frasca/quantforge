"""Do base cases need more profit per added dollar of sales than ever before? (FINDING-625)

From backend/: PYTHONPATH=. uv run python ../docs/evidence/FINDING-625/kept.py
"""

import csv
import json
from pathlib import Path

from app.research.equity.scenario import DossierInputs, evaluate

HERE = Path(__file__).resolve().parent
EQUITY = HERE.parents[1] / "equity"
SPAN, MIN_RISE, MIN_SPANS = 3, 0.05, 3


def series(figures: dict, names: tuple[str, ...]) -> list[dict[str, float]]:
    return [
        {end: row["value"] for end, row in tag["annual"].items()}
        for name, tag in figures.items()
        if name.startswith(names)
    ]


def spans(
    sales: dict[str, float], profit: dict[str, float]
) -> list[tuple[int, int, float]]:
    by_year = {int(end[:4]): end for end in sorted(sales) if end in profit}
    found = []
    for year, end in by_year.items():
        later = by_year.get(year + SPAN)
        if later and sales[later] >= sales[end] * (1 + MIN_RISE) > 0:
            share = (profit[later] - profit[end]) / (sales[later] - sales[end])
            found.append((year, year + SPAN, share))
    return found


def page(folder: Path) -> dict | None:
    raw = json.loads((folder / "inputs.json").read_text())
    base = raw["cases"]["base"]
    if base["revenue_growth"] <= 0 or base["final_margin"] <= raw["current_margin"]:
        return None
    figures = json.loads((folder / "facts.json").read_text())["figures"]
    margins = json.loads((folder / "margins.json").read_text()).get("annual", {})
    options = series(figures, ("Revenue", "SalesRevenue"))
    sales = max(options, key=lambda s: len(set(s) & set(margins)), default={})
    owner = {end: sales[end] * margins[end] for end in sales if end in margins}
    income = max(series(figures, ("NetIncomeLoss", "ProfitLoss")), key=len, default={})
    history = [spans(sales, owner), spans(sales, income)]
    start, years = raw["revenue"], raw["years"]
    end = start * (1 + base["revenue_growth"]) ** years
    before = start * raw["current_margin"]
    needed = (end * base["final_margin"] - before) / (end - start)
    result = evaluate(DossierInputs.model_validate(raw))["base"].annual_return
    row = {
        "page": folder.name,
        "needed": needed,
        "return": result,
        "spans": len(history[0]),
    }
    shares = [s for h in history for *_, s in h]
    row["best"] = max(shares) if len(history[0]) >= MIN_SPANS else None
    row["capped"] = None
    if row["best"] is not None and needed > row["best"]:
        margin = max((before + (end - start) * row["best"]) / end, 0.001)
        base["final_margin"] = margin
        row["capped"] = evaluate(DossierInputs.model_validate(raw))[
            "base"
        ].annual_return
    row["beats"] = []
    for h in history:
        last = max((s for s in h), default=None, key=lambda s: s[1])
        earlier = [s[2] for s in h if last and s[1] <= last[0]]
        if last and len(earlier) >= MIN_SPANS:
            row["beats"].append(last[2] > max(earlier))
    return row


def main() -> None:
    folders = sorted(p.parent for p in EQUITY.glob("*/inputs.json"))
    rows = [row for f in folders if (row := page(f))]
    judged = [r for r in rows if r["best"] is not None]
    flagged = [r for r in judged if r["capped"] is not None]
    fell = [r for r in flagged if r["return"] >= 0.10 > r["capped"]]
    good = [r for r in judged if r["return"] >= 0.10]
    beats = [b for r in rows for b in r["beats"]]
    print(
        f"pages {len(folders)}, rising sales and margin {len(rows)}, judged {len(judged)}"
    )
    print(
        f"flagged {len(flagged)}; at 10 % or more: {len(good)} judged, {len(fell)} fall below"
    )
    print(f"latest span above all earlier ones: {sum(beats)} of {len(beats)}")
    for r in sorted(fell, key=lambda r: r["capped"] - r["return"]):
        print(
            f"{r['page']:<20} needs {r['needed']:6.1%} best {r['best']:6.1%}"
            f" return {r['return']:6.1%} -> {r['capped']:6.1%} ({r['spans']} spans)"
        )
    with (HERE / "pages.csv").open("w", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["page", "needed", "best", "return", "capped", "spans"])
        for r in rows:
            cells = [r[k] for k in ("needed", "best", "return", "capped")]
            texts = ["" if c is None else f"{c:.4f}" for c in cells]
            writer.writerow([r["page"], *texts, r["spans"]])


if __name__ == "__main__":
    main()
