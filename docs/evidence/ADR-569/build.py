"""Build the two tables of ADR-569 from the Labor Department's yearly tables of jobs.

Usage: python -I build.py ZIP_DIR OUT_DIR   (needs the python-calamine package)

ZIP_DIR holds oesm03in4.zip to oesm24in4.zip from https://www.bls.gov/oes/tables.htm.
"""

import csv
import io
import math
import sys
import zipfile
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from python_calamine import CalamineWorkbook

# Ken French's industry and the starts of the NAICS codes closest to it.
INDUSTRIES = {
    "Food": "311",
    "Beer": "3121 3120",
    "Smoke": "3122",
    "Toys": "3399",
    "Fun": "711 713 512",
    "Books": "5111 5131",
    "Hshld": "3255 3256 3250A2 3352 337",
    "Clths": "315 3162",
    "Hlth": "621 622 623",
    "MedEq": "3391",
    "Drugs": "3254",
    "Chems": "3251 3252 3253 3259 3250A1",
    "Rubbr": "326",
    "Txtls": "313 314",
    "BldMt": "321 327",
    "Cnstr": "236 237 238",
    "Steel": "331",
    "FabPr": "332",
    "Mach": "333",
    "ElcEq": "3351 3353 3359",
    "Autos": "3361 3362 3363",
    "Aero": "3364",
    "Ships": "3365 3366",
    "Mines": "2122 2123",
    "Coal": "2121",
    "Oil": "2111 2131 3241",
    "Util": "2211 2212",
    "Telcm": "515 516 517",
    "PerSv": "611 624 812",
    "BusSv": "5411 5412 5413 5414 5416 5417 5418 5419 561",
    "Hardw": "3341",
    "Softw": "5112 5132 5415 518 519",
    "Chips": "3342 3343 3344",
    "LabEq": "3345",
    "Paper": "3221",
    "Boxes": "3222",
    "Trans": "481 482 483 484 485 486 487 488 492 493",
    "Whlsl": "423 424",
    "Rtail": "44 45",
    "Meals": "721 722",
    "Banks": "5221 5223 5220A1",
    "Insur": "524",
    "RlEst": "531",
    "Fin": "5222 523 525",
}
STARTS = sorted(
    ((start, name) for name, starts in INDUSTRIES.items() for start in starts.split()),
    key=lambda pair: -len(pair[0]),
)
HOURS = 2080.0


def number(value: object) -> float | None:
    """None for a figure the department keeps back."""
    try:
        return float(str(value).replace(",", ""))
    except ValueError:
        return None


def rows(archive: Path) -> list[dict[str, object]]:
    found = []
    with zipfile.ZipFile(archive) as files:
        names = [
            n
            for n in files.namelist()
            if "nat4d" in n.lower() and "owner" not in n.lower()
        ]
        for name in names:
            sheet = CalamineWorkbook.from_filelike(
                io.BytesIO(files.read(name))
            ).get_sheet_by_index(0)
            head, *body = sheet.to_python()
            keys = [str(cell).strip().upper() for cell in head]
            found += [dict(zip(keys, row, strict=True)) for row in body]
    return found


def workers(archive: Path) -> dict[tuple[str, str], tuple[float, float]]:
    """Jobs and yearly pay in each industry and detailed occupation."""
    jobs: dict[tuple[str, str], float] = {}
    pay: dict[tuple[str, str], float] = {}
    top = 0.0
    capped = []
    for row in rows(archive):
        kind = (
            str(row.get("GROUP", row.get("OCC_GROUP", row.get("O_GROUP", ""))))
            .strip()
            .lower()
        )
        code = str(row["OCC_CODE"]).strip()
        if kind not in ("", "detailed", "detail") or code.endswith("0000"):
            continue
        industry = str(row["NAICS"]).strip().split(".")[0]
        many = number(row["TOT_EMP"])
        if not many:
            continue
        key = (industry, code)
        jobs[key] = many
        yearly = number(row["A_MEAN"])
        hourly = number(row["H_MEAN"])
        if yearly is None and hourly is not None:
            yearly = hourly * HOURS
        if yearly is not None:
            pay[key] = yearly
            top = max(top, yearly)
        elif "#" in f"{row['A_MEAN']}{row['H_MEAN']}":
            capped.append(key)
    pay |= dict.fromkeys(capped, top)
    total: dict[str, float] = defaultdict(float)
    known: dict[str, float] = defaultdict(float)
    for (industry, code), yearly in pay.items():
        total[code] += yearly * jobs[industry, code]
        known[code] += jobs[industry, code]
    return {
        key: (many, pay[key] if key in pay else total[key[1]] / known[key[1]])
        for key, many in jobs.items()
        if key in pay or key[1] in known
    }


def place(naics: str) -> str | None:
    return next((name for start, name in STARTS if naics.startswith(start)), None)


def measures(
    table: dict[tuple[str, str], tuple[float, float]],
) -> tuple[dict[str, float], dict[tuple[str, str], float]]:
    everywhere: dict[str, float] = defaultdict(float)
    squares: dict[str, float] = defaultdict(float)
    for (_, code), (many, _) in table.items():
        everywhere[code] += many
        squares[code] += many * many
    crowded = {code: squares[code] / everywhere[code] ** 2 for code in everywhere}
    bills: dict[str, dict[str, float]] = {
        name: defaultdict(float) for name in INDUSTRIES
    }
    for (naics, code), (many, yearly) in table.items():
        name = place(naics)
        if name:
            bills[name][code] += many * yearly
    mobile = {}
    for name, bill in bills.items():
        whole = sum(bill.values())
        if whole:
            mobile[name] = whole / sum(
                crowded[code] * paid for code, paid in bill.items()
            )
    size = {
        name: math.sqrt(sum(p * p for p in bill.values()))
        for name, bill in bills.items()
    }
    links = {}
    for one in mobile:
        for other in mobile:
            if one < other:
                shared = sum(
                    p * bills[other].get(code, 0.0) for code, p in bills[one].items()
                )
                links[one, other] = shared / (size[one] * size[other])
    return mobile, links


def year_of(
    source: Path, year: int
) -> tuple[dict[str, float], dict[tuple[str, str], float]]:
    return measures(workers(source / f"oesm{year % 100:02d}in4.zip"))


def main(source: Path, out: Path) -> None:
    years = range(2003, 2025)
    with ProcessPoolExecutor(4) as pool:
        found = list(pool.map(year_of, [source] * len(years), years))
    with (out / "mobility.csv").open("w") as a, (out / "links.csv").open("w") as b:
        first, second = (
            csv.writer(a, lineterminator="\n"),
            csv.writer(b, lineterminator="\n"),
        )
        first.writerow(["year", "industry", "mobility"])
        second.writerow(["year", "industry", "other", "alike"])
        for year, (mobile, links) in zip(years, found, strict=True):
            if set(mobile) != set(INDUSTRIES):
                raise SystemExit(
                    f"{year} lacks {sorted(set(INDUSTRIES) - set(mobile))}"
                )
            first.writerows(
                [year, name, f"{value:.4f}"] for name, value in sorted(mobile.items())
            )
            second.writerows(
                [year, *pair, f"{value:.4f}"] for pair, value in sorted(links.items())
            )


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
