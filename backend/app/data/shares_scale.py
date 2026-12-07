"""Corroborated diluted-shares scale repair (ADR-432, FINDING-360's frozen classifier)."""

import math
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

_CONSISTENT = math.log(1.25)
_AGREE = math.log(2.0)
_SCALE_KS = (-2, -1, 1, 2)
_MIN_NET_INCOME = 1_000_000.0


@dataclass(frozen=True)
class ShareYear:
    eps: float | None
    shares: float | None
    net_income: float | None
    cover: float | None


def _rho(year: ShareYear) -> float | None:
    """Identity ratio for a checkable year, else None."""
    eps, shares, ni = year.eps, year.shares, year.net_income
    if eps is None or shares is None or ni is None:
        return None
    if not all(math.isfinite(v) and v != 0 for v in (eps, shares, ni)):
        return None
    if abs(ni) < _MIN_NET_INCOME:
        return None
    return eps * shares / ni


def _consistent(year: ShareYear) -> bool:
    rho = _rho(year)
    return rho is not None and rho > 0 and abs(math.log(rho)) <= _CONSISTENT


def _agrees(a: float, b: float) -> bool:
    return abs(math.log(a / b)) <= _AGREE


def _scale_ks(rho: float) -> list[int]:
    return [k for k in _SCALE_KS if abs(math.log(rho) - 3 * k * math.log(10)) <= _CONSISTENT]


def scale_suspect(eps: float | None, shares: float | None, net_income: float | None) -> bool:
    """Whether the identity flags a potential 10^(3k) shares-scale error (ADR-433)."""
    rho = _rho(ShareYear(eps=eps, shares=shares, net_income=net_income, cover=None))
    if rho is None or rho <= 0 or abs(math.log(rho)) <= _CONSISTENT:
        return False
    return bool(_scale_ks(rho))


def _candidate(year: ShareYear) -> tuple[int, float] | None:
    """(k, repaired shares) when identity and cover agree on a scale, else None."""
    rho = _rho(year)
    if rho is None or rho <= 0 or abs(math.log(rho)) <= _CONSISTENT:
        return None
    ks = _scale_ks(rho)
    cover = year.cover
    if len(ks) != 1 or cover is None or not math.isfinite(cover) or cover <= 0:
        return None
    (k,) = ks
    shares = year.shares
    if shares is None:
        return None
    repaired = shares * 10 ** (-3 * k)
    if _agrees(repaired, cover) and not _agrees(shares, cover):
        return k, repaired
    return None


def scale_repairs(years: Mapping[int, ShareYear]) -> dict[int, int]:
    """Fiscal year -> k for years whose shares should be rescaled by 10^(-3k).

    Notes: requires the identity scale AND the same filing's cover value to agree, and no
    consistent neighbour year (raw values) to contradict the repaired shares. This flags a
    potential tagging-unit error; it is not a correctness claim (rule 6).
    """
    repairs: dict[int, int] = {}
    for fy, year in years.items():
        candidate = _candidate(year)
        if candidate is None:
            continue
        k, repaired = candidate
        neighbours = [
            n.shares
            for n in (years.get(fy - 1), years.get(fy + 1))
            if n is not None and n.shares is not None and _consistent(n)
        ]
        if neighbours and not any(_agrees(repaired, s) for s in neighbours):
            continue
        repairs[fy] = k
    return repairs


def cover_shares_by_accn(company_facts: Mapping[str, Any]) -> dict[str, float]:
    """Accession -> its single distinct positive dei:EntityCommonStockSharesOutstanding."""
    node = company_facts.get("facts", {}).get("dei", {}).get("EntityCommonStockSharesOutstanding")
    rows = (node or {}).get("units", {}).get("shares", [])
    values: dict[str, set[float]] = {}
    for row in rows:
        accn, val = row.get("accn"), row.get("val")
        if not accn or not isinstance(val, int | float) or isinstance(val, bool):
            continue
        values.setdefault(str(accn), set()).add(float(val))
    return {
        accn: next(iter(vals))
        for accn, vals in values.items()
        if len(vals) == 1 and math.isfinite(next(iter(vals))) and next(iter(vals)) > 0
    }
