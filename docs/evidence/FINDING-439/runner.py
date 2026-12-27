"""Read only the published equity directory at the fixed revision. Run from backend/."""

import json
import subprocess
import tarfile
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory

from app.research.equity.corrections import Corrections, correct, fade
from app.research.equity.scenario import DossierInputs, evaluate
from app.research.equity.shortlist import read_entries, shortlisted
from app.research.equity.trading_costs import net_preview

REV = "763c18374c60292b59982248092655b497c8a42b"
BUY, SELL = 1.001, 0.999


def measure(inputs: DossierInputs, stress: float) -> dict[str, float | str]:
    base = inputs.cases["base"]
    result = evaluate(inputs)["base"]
    start = inputs.revenue * inputs.current_margin
    end = result.owner_earnings[-1]
    net_debt = inputs.debt + base.claims - inputs.cash
    value = inputs.price * inputs.shares + net_debt
    if min(start, end, value) <= 0:
        return {"status": "unavailable"}
    entry = value / start
    retained = (
        sum(result.owner_earnings) - inputs.years * inputs.after_tax_interest - net_debt
    )
    needed = (
        inputs.price * inputs.shares * BUY / SELL * 1.10**inputs.years - retained
    ) / end

    def net(multiple: float) -> float:
        cases = {"base": base.model_copy(update={"exit_multiple": multiple})}
        changed = inputs.model_copy(update={"cases": cases})
        return net_preview(changed, 10, 10)["cases"]["base"]["net_annual_return"]

    if needed >= 0 and abs(net(needed) - 0.10) > 1e-12:
        raise ValueError("break-even check failed")
    return {
        "status": "measured",
        "entry": entry,
        "exit": base.exit_multiple,
        "needed": needed,
        "room": entry - needed,
        "fee_net": net(base.exit_multiple),
        "flat_net": net(min(entry, base.exit_multiple)),
        "down_net": net(min(0.9 * entry, base.exit_multiple)),
        "stress_net": (1 + stress) * (SELL / BUY) ** (1 / inputs.years) - 1,
    }


def audit(root: Path) -> dict[str, object]:
    entries = read_entries(root)
    kept = shortlisted(entries)
    checked = [e for e in kept if e.corrected is not None]
    selected = [
        e for e in checked if e.corrected[0] >= 0.10 and e.corrected[1] >= -0.10
    ]
    counts = [len(group) for group in (entries, kept, checked, selected)]
    if counts != [410, 41, 38, 14]:
        raise ValueError(f"unexpected denominators {counts}")
    rows = {}
    for entry in sorted(selected, key=lambda e: e.symbol):
        folder = root / entry.folder
        path = folder / "corrections.json"
        corr = (
            Corrections.model_validate_json(path.read_text()) if path.exists() else None
        )
        average = corr.five_year_average if corr else None
        if average is None and (folder / "margins.json").exists():
            average = json.loads((folder / "margins.json").read_text())[
                "five_year_average"
            ]
        main = DossierInputs.model_validate_json((folder / "inputs.json").read_text())
        if main.years != 3 or main.symbol != entry.symbol:
            raise ValueError(entry.folder)
        base = correct(main, corr) if corr else main
        if average is not None:
            base = fade(base, average)
        stresses = []
        for source in sorted(folder.glob("inputs-*.json")):
            other = DossierInputs.model_validate_json(source.read_text())
            if (other.symbol, other.price, other.price_date, other.years) != (
                main.symbol,
                main.price,
                main.price_date,
                main.years,
            ):
                raise ValueError(source)
            stresses.extend(evaluate(correct(other, corr) if corr else other).values())
        worst = min(row.annual_return for row in stresses)
        if (evaluate(base)["base"].annual_return, worst) != entry.corrected:
            raise ValueError(f"failed corrected replay: {entry.folder}")
        rows[entry.folder] = measure(base, worst)
    passed = {
        key: sum(
            row["status"] == "measured"
            and row[key] >= 0.10
            and row["stress_net"] >= -0.10
            for row in rows.values()
        )
        for key in ("fee_net", "flat_net", "down_net")
    }
    return {"revision": REV, "counts": counts, "passed": passed, "rows": rows}


if __name__ == "__main__":
    repo = Path(__file__).resolve().parents[3]
    data = subprocess.check_output(
        ["git", "-C", str(repo), "archive", REV, "docs/equity"]
    )
    with TemporaryDirectory() as tmp, tarfile.open(fileobj=BytesIO(data)) as archive:
        archive.extractall(tmp, filter="data")
        print(json.dumps(audit(Path(tmp) / "docs/equity"), indent=2, allow_nan=False))
