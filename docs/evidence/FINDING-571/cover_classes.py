"""Synthetic SEC cover example. From backend run with PYTHONPATH=."""

import runpy
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import pandas as pd


def measure(root: Path, tickers: tuple[str, ...]) -> tuple[int, float | None]:
    builder = Path(__file__).resolve().parents[1] / "ADR-572/build.py"
    fails, reports, shares = (root / name for name in ("fails", "reports", "shares"))
    for folder in (fails, reports, shares):
        folder.mkdir()
    codes = root / "codes.zip"
    with ZipFile(codes, "w") as archive:
        archive.writestr("codes.txt", " 1 Toy Example\n    1234-1234\n")
    (reports / "2022q4.txt").write_text(
        "cik\tsic\tform\tfiled\tinstance\n1\t1234\t10-K\t20221220\txyz-20221201.xml\n"
    )
    (shares / "2022Q3.json").write_text('[[1,"2022-09-30",100000]]')
    with ZipFile(fails / "202301.zip", "w") as archive:
        archive.writestr(
            "fails.txt",
            "date|id|symbol|quantity|name|price\n"
            + "".join(f"20230110|{t}|{t}|100|Toy|.\n" for t in tickers),
        )
    runpy.run_path(str(builder))["main"](fails, reports, shares, codes, root)
    counts = pd.read_csv(root / "companies.csv", index_col="month")
    means = pd.read_csv(root / "undelivered.csv", index_col="month")
    assert list(counts.index) == list(means.index) == ["2023-01"]
    if "Toy" not in counts:
        assert "Toy" not in means
        return 0, None
    return int(counts.at["2023-01", "Toy"]), float(means.at["2023-01", "Toy"])


def check() -> None:
    for tickers, expected in [
        (("XYZ",), (1, 0.001)),
        (("XYZ.B",), (0, None)),
        (("XYZ", "XYZ.B"), (1, 0.001)),
    ]:
        with TemporaryDirectory() as temp:
            actual = measure(Path(temp), tickers)
        assert actual == expected
        print(tickers, actual)


if __name__ == "__main__":
    check()
