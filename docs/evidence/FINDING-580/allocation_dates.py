"""ADR-580 capital weights, without returns. Run from backend with PYTHONPATH=."""

import pandas as pd

from app.research.lab.cash_deals import account, chosen
from scripts.cash_deals import CHECKSUMS, END, START, TABLES, _registered


def weight(n: int) -> float:
    """Recover one row's coefficient from the real account code with zero bills."""
    if not n:
        return 0.0
    basis = pd.DataFrame([[1.0] + [0.0] * (n - 1) + [float("nan")]])
    return float(account(basis, pd.Series([0.0])).iloc[0])


def audit(dates: pd.DataFrame, start: str, end: str) -> pd.DataFrame:
    records = []
    for month in pd.period_range(start, end, freq="M"):
        touched = dates[
            (dates.buy_day <= month.end_time) & (dates.end_day >= month.start_time)
        ]
        opening = int((touched.buy_day < month.start_time).sum())
        first = touched.loc[touched.buy_day >= month.start_time, "buy_day"].min()
        # Count even deals already exited by the first new purchase.
        first_day = (
            len(touched) if pd.isna(first) else int((touched.buy_day <= first).sum())
        )
        later = int((touched.filed > first).sum())
        total = len(touched)
        full = weight(total)
        records.append(
            dict(
                month=month,
                first_buy=first,
                opening=opening,
                first_day=first_day,
                union=total,
                later_filings=later,
                open_changed=opening > 0 and weight(opening) > full,
                first_changed=weight(first_day) > full,
                unfiled_changed=weight(total - later) > full,
            )
        )
    return pd.DataFrame(records)


def report() -> None:
    path = _registered(TABLES / "deals.csv", CHECKSUMS["deals.csv"])
    dates = ["filed", "buy_day", "end_day"]
    source = pd.read_csv(
        path, usecols=["deal", "offer", "buy_price", *dates], parse_dates=dates
    )
    selected = chosen(source)
    assert len(selected) == selected.deal.nunique() == 533
    assert (selected.filed < selected.buy_day).all()
    assert (selected.buy_day <= selected.end_day).all()
    table = audit(selected[dates], START, END)
    print("Deals, months:", len(selected), len(table))
    print(table[["open_changed", "first_changed", "unfiled_changed"]].sum())
    print(table[table.unfiled_changed].head(1).to_string(index=False))


def check() -> None:
    dates = pd.DataFrame(
        {
            "filed": pd.to_datetime(["2020-01-01"] * 19 + ["2020-02-01", "2020-02-18"]),
            "buy_day": pd.to_datetime(
                ["2020-01-02"] * 19 + ["2020-02-03", "2020-02-20"]
            ),
            "end_day": pd.to_datetime(["2020-02-01"] * 19 + ["2020-02-21"] * 2),
        }
    )
    row = audit(dates, "2020-02", "2020-02").iloc[0]
    assert (row.opening, row.first_day, row.union, row.later_filings) == (19, 20, 21, 1)
    assert row.open_changed and row.first_changed and row.unfiled_changed
    assert weight(20) == 0.05 and weight(21) == 1 / 21
    # Below the cap the month count can change without changing the weight.
    small = audit(dates.iloc[1:], "2020-02", "2020-02").iloc[0]
    assert not (small.open_changed or small.first_changed or small.unfiled_changed)
    # Earlier filing, later purchase: separate the two information tests.
    dates.loc[20, "filed"] = pd.Timestamp("2020-02-03")
    known = audit(dates, "2020-02", "2020-02").iloc[0]
    assert known.first_changed and not known.unfiled_changed


if __name__ == "__main__":
    check()
    report()
