"""Run from backend with PYTHONPATH=. Only synthetic input goes to the ADR-572 builder."""

import json
import math
import runpy
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import pandas as pd

from app.research.lab.undelivered_shares import scores

BUILDER = Path(__file__).resolve().parents[1] / "ADR-572/build.py"


def build(root: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    fails, reports, shares = (root / name for name in ("fails", "reports", "shares"))
    for directory in (fails, reports, shares):
        directory.mkdir()
    codes = root / "codes.zip"
    with ZipFile(codes, "w") as archive:
        archive.writestr("codes.txt", " 1 Toy Invented industry\n    1234-1234\n")
    names = ["AAA", "BBB", "CCC", "DDD", "EEE", "FFF"]
    filings = "cik\tsic\tform\tfiled\tinstance\n" + "".join(
        f"{i}\t1234\t10-K\t20221220\t{name}-20221201.xml\n"
        for i, name in enumerate(names, 1)
    )
    (reports / "2022q4.txt").write_text(filings)
    for quarter in pd.period_range("2022Q3", "2023Q3", freq="Q"):
        rows = [[i, str(quarter.end_time.date()), 100_000] for i in range(1, 7)]
        (shares / f"{quarter}.json").write_text(json.dumps(rows))
    for i, month in enumerate(pd.period_range("2023-01", periods=13, freq="M")):
        # One observed settlement day per file. EEE appears only in the first file.
        day = month.strftime("%Y%m") + "10"
        records = "date|id|symbol|quantity|name|price\n" + "".join(
            f"{day}|{name}|{name}|100|Toy|.\n" for name in names[: 5 if i == 0 else 4]
        )
        with ZipFile(fails / f"{day[:6]}.zip", "w") as archive:
            archive.writestr("fails.txt", records)
    runpy.run_path(str(BUILDER))["main"](fails, reports, shares, codes, root)

    def table(name: str) -> pd.DataFrame:
        frame = pd.read_csv(root / name, index_col="month")
        frame.index = pd.PeriodIndex(frame.index, freq="M")
        return frame

    return table("companies.csv"), table("undelivered.csv")


def check(root: Path) -> None:
    counts, means = build(root)
    assert counts["Toy"].iloc[-2:].tolist() == [5, 4]
    assert means["Toy"].iloc[-2:].tolist() == [0.0008, 0.001]
    chosen = pd.period_range("2024-01", periods=2, freq="M")
    assert all(math.isfinite(x) for x in means["Toy"].rolling(12).mean().tail(2))
    eligible = scores(means, counts, chosen)["Toy"].notna()
    assert eligible.tolist() == [True, False]
    print("Companies, mean failing fraction and next choice eligibility")
    for n, mean, ok in zip(
        counts["Toy"].tail(2), means["Toy"].tail(2), eligible, strict=True
    ):
        print(n, mean, ok)
    print("All six listed by construction, both months:", 4 * 100 / (6 * 100_000))


if __name__ == "__main__":
    with TemporaryDirectory() as temp:
        check(Path(temp))
