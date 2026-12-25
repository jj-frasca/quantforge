"""The insider test uses only what was public, and decides by its fixed rule."""

import gzip
import zipfile
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pytest
from scripts import insider_buyers
from scripts import insider_buying as script

from app.research.lab import insider_buying as lab
from app.research.lab.industry_batch import IndustryPanel

MONTHS = pd.period_range("2005-01", "2026-10", freq="M")
NAMES = [f"i{n:02d}" for n in range(49)]


def _frame(values: Any) -> pd.DataFrame:
    return pd.DataFrame(np.broadcast_to(values, (len(MONTHS), 49)), MONTHS, NAMES).astype(float)


def _world(edge: float) -> tuple[IndustryPanel, pd.DataFrame, pd.DataFrame]:
    """Industries whose buying rises this month earn `edge` more next month."""
    rng = np.random.default_rng(5)
    buyers = _frame(rng.integers(0, 30, (len(MONTHS), 49)))
    active = _frame(100.0)
    score = lab.unusual_buying(buyers, active)
    high = (score.rank(axis=1, ascending=False) <= 10).shift(1, fill_value=False)
    returns = 0.01 + rng.normal(0.0, 0.02, (len(MONTHS), 49)) + edge * high.to_numpy(dtype=float)
    value = _frame(returns)
    market = pd.Series(0.01, MONTHS)
    return IndustryPanel(value, value, _frame(1.0), _frame(1.0), market), buyers, active


def test_buying_is_compared_with_the_industrys_own_past() -> None:
    buyers = _frame(5.0)
    buyers.iloc[40, 3] = 25.0
    score = lab.unusual_buying(buyers, _frame(50.0))
    assert score.iloc[:11].isna().all().all()
    assert score.iloc[40].idxmax() == "i03" and score.iloc[39].abs().max() < 1e-12
    assert score.iloc[40, 3] == pytest.approx(0.4 * (1.0 - 1.0 / 41.0))
    later = buyers.copy()
    later.iloc[41:] = 50.0
    pd.testing.assert_frame_equal(
        score.iloc[:41], lab.unusual_buying(later, _frame(50.0)).iloc[:41]
    )
    assert lab.unusual_buying(buyers, _frame(9.0)).isna().all().all()


def test_chosen_industries_are_weighted_by_value() -> None:
    industries, _, _ = _world(0.0)
    industries.size.iloc[:, 1] = 3.0
    chosen = np.zeros(industries.value.shape)
    chosen[:, [0, 1]] = 0.5
    chosen[5] = 0.0
    weights = lab.by_value(industries, chosen)
    assert weights[0, :3].tolist() == [0.25, 0.75, 0.0]
    assert weights[5].sum() == 0.0
    industries.size.iloc[7, 1] = np.nan
    with pytest.raises(ValueError, match="no market value"):
        lab.by_value(industries, chosen)


def test_a_real_effect_is_found_and_none_is_not() -> None:
    real = lab.run_once(*_world(0.01))
    assert real.supported and real.start == "2007-07" and real.end == "2026-10"
    assert 0.0 < real.yearly_turnover <= 12.0
    nothing = lab.run_once(*_world(0.0))
    assert not nothing.supported and nothing.yearly_vs_market < 0.0


def test_an_effect_in_one_half_only_is_not_supported() -> None:
    industries, buyers, active = _world(0.04)
    industries.value.loc[lab.MIDDLE + 1 :] = 0.009
    result = lab.run_once(industries, buyers, active)
    assert result.p_vs_market <= lab.ALPHA and result.second_half_vs_market < 0.0
    assert not result.supported


def test_incomplete_tables_are_refused() -> None:
    industries, buyers, active = _world(0.0)
    with pytest.raises(ValueError, match="other industries"):
        lab.run_once(industries, buyers.drop(columns="i00"), active)
    with pytest.raises(ValueError, match="too few"):
        lab.run_once(industries, buyers.loc[:"2020-01"], active)


def _tsv(*rows: dict[str, str]) -> str:
    return "\n".join(["\t".join(rows[0]), *("\t".join(row.values()) for row in rows)]) + "\n"


def _quarter(folder: Path) -> None:
    def filing(key: str, day: str, company: str, kind: str = "4") -> dict[str, str]:
        return {
            "ACCESSION_NUMBER": key,
            "FILING_DATE": day,
            "DOCUMENT_TYPE": kind,
            "ISSUERCIK": company,
        }

    def owner(key: str, role: str) -> dict[str, str]:
        return {"ACCESSION_NUMBER": key, "RPTOWNER_RELATIONSHIP": role}

    def trade(key: str, code: str, sign: str, price: str) -> dict[str, str]:
        return {
            "ACCESSION_NUMBER": key,
            "TRANS_CODE": code,
            "TRANS_ACQUIRED_DISP_CD": sign,
            "TRANS_PRICEPERSHARE": price,
        }

    with zipfile.ZipFile(folder / "2010q1_form345.zip", "w") as archive:
        archive.writestr(
            "SUBMISSION.tsv",
            _tsv(
                filing("a", "04-JAN-2010", "0000000001"),
                filing("b", "05-JAN-2010", "2"),
                filing("c", "05-JAN-2010", "3"),
                filing("d", "05-JAN-2010", "4"),
                filing("e", "05-JAN-2010", "5", "4/A"),
                filing("f", "29-JAN-2010", "6"),
                filing("g", "05-JAN-2010", "7"),
                filing("h", "05-JAN-2010", "99"),
                filing("i", "02-AUG-2010", "6"),
            ),
        )
        archive.writestr(
            "REPORTINGOWNER.tsv",
            _tsv(
                owner("a", "Director,Officer"),
                owner("b", "TenPercentOwner"),
                *(owner(key, "Officer") for key in "cdefghi"),
            ),
        )
        archive.writestr(
            "NONDERIV_TRANS.tsv",
            _tsv(
                trade("a", "P", "A", "10.5"),
                trade("b", "P", "A", "10.5"),
                trade("c", "S", "D", "10.5"),
                trade("d", "P", "A", ""),
                *(trade(key, "P", "A", "1") for key in "efhi"),
                trade("g", "P", "D", "1"),
            ),
        )


def test_only_market_purchases_by_managers_count(tmp_path: Path) -> None:
    _quarter(tmp_path)
    codes, definitions, out = tmp_path / "sic.csv", tmp_path / "d.zip", tmp_path / "out.csv.gz"
    codes.write_text("1,100\n2,100\n3,100\n4,100\n5,100\n6,100\n7,100\n")
    with zipfile.ZipFile(definitions, "w") as archive:
        archive.writestr("d.txt", " 1 Agric  Agriculture\n          0100-0199 Crops\n")
    insider_buyers.main([str(tmp_path), str(codes), str(definitions), str(out)])
    rows = gzip.decompress(out.read_bytes()).decode().splitlines()
    assert rows[0] == "month,industry,buyers"
    # Filed on 29 January, the month's last weekday, company 6 first counts in February.
    assert rows[1:] == ["2010-06,Agric,2", "2010-07,Agric,1", "2010-08,Agric,1"]


def test_the_script_runs_once_on_registered_files(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(script, "load", lambda *_: _world(0.01))
    args = ["i.zip", "f.zip", str(tmp_path / "out")]
    script.main(args)
    assert '"supported": true' in (tmp_path / "out" / "result.json").read_text()
    with pytest.raises(SystemExit, match="runs once"):
        script.main(args)


def test_an_unregistered_file_is_refused(tmp_path: Path) -> None:
    wrong = tmp_path / "wrong.zip"
    wrong.write_bytes(b"x")
    with pytest.raises(SystemExit, match="not the registered file"):
        script.load(wrong, wrong)


def test_the_committed_tables_cover_every_month() -> None:
    buyers, active = script.tables()
    assert buyers.index[0] == pd.Period("2006-06", "M") and buyers.index[-1] >= lab.END - 1
    assert buyers.shape[1] == 49
    ranked = lab.unusual_buying(buyers, active).loc[lab.START - 1 : lab.END - 1]
    assert ranked.notna().sum(axis=1).min() >= 40
