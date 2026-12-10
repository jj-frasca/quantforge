import zipfile
from datetime import date
from pathlib import Path

import pytest

from app.research.cross_sectional.fsds_filings import (
    SicRecord,
    parse_fsds_quarter,
    read_fsds_zip,
    sic_as_of,
    sic_records,
)

SUB_HEADER = "adsh\tcik\tname\tsic\tform\tperiod\tfy\tfp\tfiled\n"
NUM_HEADER = "adsh\ttag\tversion\tcoreg\tddate\tqtrs\tuom\tvalue\tfootnote\n"


def _sub(*rows: str) -> str:
    return SUB_HEADER + "".join(r + "\n" for r in rows)


def _num(*rows: str) -> str:
    return NUM_HEADER + "".join(r + "\n" for r in rows)


SUB_10K = "0001-21-000001\t320193\tAPPLE INC\t3571\t10-K\t20200930\t2020\tFY\t20201030"


def test_parse_reads_gross_profit_and_assets_from_annual_context() -> None:
    num = _num(
        "0001-21-000001\tGrossProfit\tus-gaap/2020\t\t20200930\t4\tUSD\t104956000000\t",
        "0001-21-000001\tAssets\tus-gaap/2020\t\t20200930\t0\tUSD\t323888000000\t",
        "0001-21-000001\tGrossProfit\tus-gaap/2020\t\t20190930\t4\tUSD\t98392000000\t",
    )
    [filing] = parse_fsds_quarter(_sub(SUB_10K), num)
    assert filing.cik == "0000320193"
    assert filing.form == "10-K"
    assert filing.filed == date(2020, 10, 30)
    assert filing.fiscal_year_end == date(2020, 9, 30)
    assert filing.gross_profit == 104956000000.0
    assert filing.total_assets == 323888000000.0


def test_parse_uses_project_revenue_and_cost_tag_order() -> None:
    num = _num(
        "0001-21-000001\tRevenues\tus-gaap/2020\t\t20200930\t4\tUSD\t500\t",
        "0001-21-000001\tRevenueFromContractWithCustomerExcludingAssessedTax\tus-gaap/2020\t\t20200930\t4\tUSD\t400\t",
        "0001-21-000001\tCostOfRevenue\tus-gaap/2020\t\t20200930\t4\tUSD\t300\t",
        "0001-21-000001\tCostOfGoodsAndServicesSold\tus-gaap/2020\t\t20200930\t4\tUSD\t250\t",
        "0001-21-000001\tAssets\tus-gaap/2020\t\t20200930\t0\tUSD\t1000\t",
    )
    [filing] = parse_fsds_quarter(_sub(SUB_10K), num)
    assert filing.gross_profit is None
    assert filing.revenues == 400.0
    assert filing.cost_of_revenue == 250.0


def test_parse_ignores_amendments_transition_reports_and_other_forms() -> None:
    sub = _sub(
        SUB_10K.replace("10-K\t", "10-K/A\t"),
        "0002-21-000002\t1\tX\t1000\t10-KT\t20200930\t2020\tFY\t20201030",
        "0003-21-000003\t2\tY\t1000\t10-Q\t20200930\t2020\tQ3\t20201030",
    )
    assert parse_fsds_quarter(sub, _num()) == []


def test_parse_ignores_coregistrant_segment_wrong_unit_period_and_duration() -> None:
    num = _num(
        "0001-21-000001\tGrossProfit\tus-gaap/2020\tSubCo\t20200930\t4\tUSD\t1\t",
        "0001-21-000001\tGrossProfit\tus-gaap/2020\t\t20200930\t4\tEUR\t2\t",
        "0001-21-000001\tGrossProfit\tus-gaap/2020\t\t20200930\t1\tUSD\t3\t",
        "0001-21-000001\tGrossProfit\tus-gaap/2020\t\t20190930\t4\tUSD\t4\t",
        "0001-21-000001\tAssets\tus-gaap/2020\t\t20200930\t4\tUSD\t5\t",
    )
    [filing] = parse_fsds_quarter(_sub(SUB_10K), num)
    assert filing.gross_profit is None
    assert filing.total_assets is None


def test_parse_skips_segment_rows_when_column_present() -> None:
    sub = _sub(SUB_10K)
    num = (
        "adsh\ttag\tversion\tddate\tqtrs\tuom\tsegments\tcoreg\tvalue\tfootnote\n"
        "0001-21-000001\tGrossProfit\tus-gaap/2020\t20200930\t4\tUSD\tProduct=Mac;\t\t7\t\n"
        "0001-21-000001\tGrossProfit\tus-gaap/2020\t20200930\t4\tUSD\t\t\t9\t\n"
    )
    [filing] = parse_fsds_quarter(sub, num)
    assert filing.gross_profit == 9.0


def test_parse_conflicting_duplicate_values_make_the_field_missing() -> None:
    num = _num(
        "0001-21-000001\tGrossProfit\tus-gaap/2020\t\t20200930\t4\tUSD\t10\t",
        "0001-21-000001\tGrossProfit\tus-gaap/2019\t\t20200930\t4\tUSD\t11\t",
        "0001-21-000001\tAssets\tus-gaap/2020\t\t20200930\t0\tUSD\t1\t",
        "0001-21-000001\tAssets\tus-gaap/2019\t\t20200930\t0\tUSD\t1\t",
    )
    [filing] = parse_fsds_quarter(_sub(SUB_10K), num)
    assert filing.gross_profit is None
    assert filing.total_assets == 1.0


def test_parse_rejects_missing_columns() -> None:
    with pytest.raises(ValueError):
        parse_fsds_quarter("adsh\tcik\n", _num())


def test_read_zip_parses_both_members(tmp_path: Path) -> None:
    path = tmp_path / "2020q4.zip"
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("sub.txt", _sub(SUB_10K))
        zf.writestr(
            "num.txt",
            _num("0001-21-000001\tAssets\tus-gaap/2020\t\t20200930\t0\tUSD\t8\t"),
        )
    [filing] = read_fsds_zip(path)
    assert filing.total_assets == 8.0


def test_parse_skips_rows_with_an_empty_value() -> None:
    num = _num(
        "0001-21-000001\tGrossProfit\tus-gaap/2020\t\t20200930\t4\tUSD\t\t",
        "0001-21-000001\tAssets\tus-gaap/2020\t\t20200930\t0\tUSD\t5\t",
    )
    [filing] = parse_fsds_quarter(_sub(SUB_10K), num)
    assert filing.gross_profit is None
    assert filing.total_assets == 5.0


def test_parse_admits_only_standard_us_gaap_taxonomy() -> None:
    num = _num(
        "0001-21-000001\tGrossProfit\t0001-21-000001\t\t20200930\t4\tUSD\t777\t",
        "0001-21-000001\tAssets\tifrs/2020\t\t20200930\t0\tUSD\t5\t",
    )
    [filing] = parse_fsds_quarter(_sub(SUB_10K), num)
    assert filing.gross_profit is None
    assert filing.total_assets is None


def test_parse_extension_row_does_not_collide_with_standard_row() -> None:
    num = _num(
        "0001-21-000001\tGrossProfit\tus-gaap/2020\t\t20200930\t4\tUSD\t111\t",
        "0001-21-000001\tGrossProfit\t0001-21-000001\t\t20200930\t4\tUSD\t777\t",
    )
    [filing] = parse_fsds_quarter(_sub(SUB_10K), num)
    assert filing.gross_profit == 111.0


@pytest.mark.parametrize("version", ["", "us-gaap", "us-gaap/20x0", "dei/2020"])
def test_parse_drops_unrecognised_or_missing_taxonomy(version: str) -> None:
    num = _num(f"0001-21-000001\tGrossProfit\t{version}\t\t20200930\t4\tUSD\t111\t")
    [filing] = parse_fsds_quarter(_sub(SUB_10K), num)
    assert filing.gross_profit is None


def test_parse_requires_version_column() -> None:
    num = "adsh\ttag\tcoreg\tddate\tqtrs\tuom\tvalue\n"
    with pytest.raises(ValueError, match="version"):
        parse_fsds_quarter(_sub(SUB_10K), num)


def test_sic_records_read_every_form_with_filed_date() -> None:
    sub = _sub(
        SUB_10K,
        "0002-21-000002\t320193\tAPPLE INC\t3572\t10-Q\t20201231\t2021\tQ1\t20210129",
        "0003-21-000003\t1\tX\t\t10-K\t20201231\t2020\tFY\t20210301",
    )
    assert sic_records(sub) == [
        SicRecord("0000320193", date(2020, 10, 30), 3571),
        SicRecord("0000320193", date(2021, 1, 29), 3572),
    ]


def test_sic_as_of_takes_latest_filing_on_or_before_the_date() -> None:
    records = [
        SicRecord("0000000001", date(2020, 1, 10), 3571),
        SicRecord("0000000001", date(2020, 6, 30), 6022),
        SicRecord("0000000002", date(2020, 7, 1), 2834),
    ]
    assert sic_as_of(records, date(2020, 6, 29)) == {"0000000001": 3571}
    assert sic_as_of(records, date(2020, 6, 30)) == {"0000000001": 6022}
