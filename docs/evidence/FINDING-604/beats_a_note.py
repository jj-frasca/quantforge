"""FINDING-604: how often did similar companies do well enough to beat a 3-year Treasury note at the pages' prices?

From backend/: ``PYTHONPATH=. uv run python ../docs/evidence/FINDING-604/beats_a_note.py REVENUE DEALS``

REVENUE and DEALS are the folders of FINDING-601. The yield is the Treasury's own daily figure, typed in below.
"""

import gzip
import json
import runpy
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "backend"))
from app.research.equity import base_rates as br  # noqa: E402
from app.research.equity.scenario import DossierInputs  # noqa: E402

BEFORE = runpy.run_path(
    str(HERE.parent / "FINDING-601" / "cases_without_deals.py"), run_name="before"
)
EQUITY, START_YEARS = BEFORE["EQUITY"], BEFORE["START_YEARS"]
NOTE = 0.0486  # 3-year Treasury, 29 December 2026
TARGETS = {
    "keeps_money": 0.0,
    "beats_note": NOTE,
    "beats_index": 0.08,
}


def return_at(page: DossierInputs, ratio: float) -> float:
    """Yearly return if owner earnings end at `ratio` times today's: `br.ratio_needed` turned round."""
    case, years = page.cases["base"], page.years
    today = page.revenue * page.current_margin
    fixed = page.cash - page.debt - case.claims - years * page.after_tax_interest
    cash = today * ((years - 1) / 2 + ratio * (years + 1) / 2)
    worth = max(fixed + cash + today * ratio * case.exit_multiple, 0.0)
    return float((worth / (page.price * page.shares)) ** (1 / years) - 1)


def shares_met(
    windows: list[br.Window], pages: dict[str, DossierInputs], missing: str
) -> pd.DataFrame:
    """Share of the same margin band that did well enough, and the return at the band's median."""
    rows = {}
    for low, high in br.BANDS:
        band = [w.ratio for w in windows if low <= w.start_margin < high]
        known = np.sort([r for r in band if r is not None])
        lost = 0 if missing == "left_out" else len(band) - len(known)
        for name, page in pages.items():
            if not low <= page.current_margin < high:
                continue
            met = {
                k: len(known)
                - np.searchsorted(known, br.ratio_needed(page, "base", t), "left")
                for k, t in TARGETS.items()
            }
            extra = lost if missing == "met" else 0
            row = {k: float(v + extra) / (len(known) + lost) for k, v in met.items()}
            row["typical"] = return_at(page, float(np.median(known)))
            rows[name] = row
    return pd.DataFrame(rows).T


def main(revenue_folder: Path, deal_folder: Path) -> None:
    source = HERE.parent / "ADR-492" / "windows.json.gz"
    windows = [
        br.Window(*row) for row in json.loads(gzip.decompress(source.read_bytes()))
    ]
    sales = BEFORE["yearly_sales"](revenue_folder)
    paid = pd.DataFrame(
        {y: BEFORE["deals"](deal_folder, y) for y in range(2010, 2026)}
    ).reindex(sales.index)
    lookup = {y: paid[list(range(y, y + 4))].sum(axis=1).to_dict() for y in START_YEARS}
    size = {y: sales[y].to_dict() for y in START_YEARS}
    charged = [
        w
        if w.ratio is None
        else w._replace(
            ratio=w.ratio
            - 0.08
            * lookup[w.year].get(w.cik, 0.0)
            / size[w.year][w.cik]
            / w.start_margin
        )
        for w in windows
    ]
    pages = {
        p.parent.name: DossierInputs.model_validate_json(p.read_text())
        for p in sorted(EQUITY.glob("*/inputs.json"))
    }
    pages = {
        name: p
        for name, p in pages.items()
        if p.years == 3 and br.BANDS[0][0] <= p.current_margin < br.BANDS[-1][1]
    }
    listed = json.loads((EQUITY / "companies.json").read_text())["companies"]
    corrected = [c["corrected_base"] for c in listed if c["corrected_base"] is not None]
    body: dict[str, object] = {
        "note": NOTE,
        "pages": len(listed),
        "base_beats_note": sum(c["base"] > NOTE for c in listed),
        "pages_with_corrections": len(corrected),
        "corrected_base_beats_note": sum(m > NOTE for m in corrected),
        "worst_case_beats_note": sum(c["worst"] > NOTE for c in listed),
        "compared": len(pages),
    }
    for label, group in (("as_filed", windows), ("purchases_charged", charged)):
        for missing in ("left_out", "missed", "met"):
            table = shares_met(group, pages, missing)
            if missing != "left_out":
                table = table[list(TARGETS)]
            body[f"{label}_{missing}"] = table.median().round(3).to_dict()
            if (label, missing) == ("purchases_charged", "left_out"):
                body["pages_where_typical_beats_note"] = int(
                    (table["typical"] > NOTE).sum()
                )
                body["by_page"] = {
                    k: v
                    for k, v in table["beats_note"].round(3).to_dict().items()
                    if v >= 0.5
                }
    short = {c["folder"] for c in listed if c["passes_corrected"]}
    table = shares_met(charged, pages, "left_out")
    body["fifteen"] = {
        k: {a: round(float(b), 3) for a, b in table.loc[k].items()}
        for k in sorted(short & set(table.index))
    }
    for name in list(pages)[::20]:
        for target in TARGETS.values():
            back = return_at(pages[name], br.ratio_needed(pages[name], "base", target))
            assert abs(back - target) < 1e-9, (name, target, back)
    (HERE / "result.json").write_text(json.dumps(body, indent=1) + "\n")
    print(json.dumps(body, indent=1))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
