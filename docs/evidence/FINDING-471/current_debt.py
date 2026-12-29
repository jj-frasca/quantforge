"""Reconcile two balance sheets in $m. Run from backend with PYTHONPATH=."""

from app.research.equity.capital_returns import capital_inputs, new_money

DATES = ("2023-09-30", "2024-09-28")
PAPER = (5985, 9967)
CURRENT = (9822, 10912)
LONG = (95281, 85750)


def measure(paper: str, aggregate: bool) -> tuple[float, float, float]:
    # Constant invented equity and profit isolate the debt contribution.
    amounts = {
        paper: PAPER,
        "LongTermDebtCurrent": CURRENT,
        "LongTermDebtNoncurrent": LONG,
        "StockholdersEquity": (100, 100),
        "OperatingIncomeLoss": (10, 10),
        "AmortizationOfIntangibleAssets": (0, 0),
    }
    if aggregate:
        amounts["DebtCurrent"] = (15807, 20879)
    tags = {}
    for tag, values in amounts.items():
        rows = []
        for i, end in enumerate(DATES):
            row = {
                "accn": "constructed",
                "form": "10-K",
                "filed": "2024-11-01",
                "end": end,
                "val": values[i] * 1_000_000,
            }
            if tag in ("OperatingIncomeLoss", "AmortizationOfIntangibleAssets"):
                row["start"] = ("2022-09-25", "2023-10-01")[i]
            rows.append(row)
        tags[tag] = {"units": {"USD": rows}}
    data = capital_inputs({"facts": {"us-gaap": tags}})
    assert not data.missing_debt
    change = new_money(data.years, *DATES)
    assert change.profit_change == 0
    return data.years[DATES[0]].debt, data.years[DATES[1]].debt, change.added


def check() -> None:
    for i, (payable, other, deferred, total) in enumerate(
        [(62611, 58829, 8061, 145308), (68960, 78304, 8249, 176392)]
    ):
        assert payable + other + deferred + PAPER[i] + CURRENT[i] == total

    for paper in ("CommercialPaper", "ShortTermBorrowings"):
        partial = measure(paper, False)
        complete = measure(paper, True)
        assert partial == (105103, 96662, -8441)
        assert complete == (111088, 106629, -4459)
        assert complete[2] - partial[2] == PAPER[1] - PAPER[0] == 3982
        print(paper, partial, complete)


if __name__ == "__main__":
    check()
