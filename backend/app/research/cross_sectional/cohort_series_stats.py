"""ADR-448: per-cohort net value (forward-fill delisting rule) and the exact sign-flip aggregate."""

import itertools
import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass

MIN_EVALUABLE = 6
ALPHA = 0.05
MAX_N = 16
_TOL = 1e-12


def net_value(closes: Mapping[str, Sequence[float | None]], cost: float) -> float:
    """Equal-dollar buy-and-hold value of 1 unit of capital, net of `cost` per side.

    A missing close is forward-filled from the last available close, so a delisted name is held at
    its last close. A name without an entry close is held as cash (no cost, no return).
    """
    if not closes:
        raise ValueError("empty account")
    lengths = {len(series) for series in closes.values()}
    if len(lengths) != 1 or 0 in lengths:
        raise ValueError("every series must share one non-zero length")
    k = len(closes)
    total = 0.0
    for series in closes.values():
        present = [p for p in series if p is not None]
        if any(not math.isfinite(p) or p <= 0 for p in present):
            raise ValueError("closes must be finite and positive")
        entry = series[0]
        if entry is None:
            total += 1.0 / k
            continue
        total += (1.0 / k) * (1 - cost) / (1 + cost) * present[-1] / entry
    return total


def excess(
    cohort: Mapping[str, Sequence[float | None]],
    eligible: Mapping[str, Sequence[float | None]],
    cost: float,
) -> float:
    return net_value(cohort, cost) - net_value(eligible, cost)


@dataclass(frozen=True)
class SignFlipResult:
    n: int
    mean: float
    p_value: float  # one-sided: share of sign-flip means >= observed
    p_lower: float  # share of sign-flip means <= observed
    upper_95: float  # one-sided 95% upper bound on the mean (inf when n is too small)


def _flip_means(xs: list[float]) -> list[float]:
    n = len(xs)
    return [
        sum(s * x for s, x in zip(signs, xs, strict=True)) / n
        for signs in itertools.product((1.0, -1.0), repeat=n)
    ]


def _shares(xs: list[float]) -> tuple[float, float]:
    observed = sum(xs) / len(xs)
    means = _flip_means(xs)
    tol = _TOL * max(1.0, abs(observed))
    upper = sum(m >= observed - tol for m in means) / len(means)
    lower = sum(m <= observed + tol for m in means) / len(means)
    return upper, lower


def sign_flip_test(xs: list[float]) -> SignFlipResult:
    """Exact one-sided sign-flip randomization test of mean > 0 (ADR-448)."""
    if not xs:
        raise ValueError("empty sample")
    if len(xs) > MAX_N:
        raise ValueError(f"exact enumeration supports at most {MAX_N} values")
    if any(not math.isfinite(x) for x in xs):
        raise ValueError("values must be finite")
    mean = sum(xs) / len(xs)
    p_value, p_lower = _shares(xs)
    upper = math.inf
    if 1 / 2 ** len(xs) <= ALPHA:
        lo, hi = mean, max(abs(x) for x in xs) + abs(mean) + 1.0
        for _ in range(60):
            mid = (lo + hi) / 2
            if _shares([x - mid for x in xs])[1] > ALPHA:
                lo = mid
            else:
                hi = mid
        upper = hi
    return SignFlipResult(len(xs), mean, p_value, p_lower, upper)


@dataclass(frozen=True)
class AggregateResult:
    verdict: str  # PASS | FAIL | INCONCLUSIVE
    test: SignFlipResult | None


def aggregate(excesses: list[float]) -> AggregateResult:
    """The single ADR-448 test over evaluable cohorts; run once, after cohort 8."""
    if len(excesses) < MIN_EVALUABLE:
        return AggregateResult("INCONCLUSIVE", None)
    test = sign_flip_test(excesses)
    return AggregateResult("PASS" if test.p_value <= ALPHA else "FAIL", test)


def sample_skewness(xs: Sequence[float]) -> float:
    """Moment skewness (population form, as in FINDING-372/373) of the cohort excesses."""
    if len(xs) < 3:
        raise ValueError("skewness needs at least 3 values")
    mean = sum(xs) / len(xs)
    var = sum((x - mean) ** 2 for x in xs) / len(xs)
    if var <= _TOL**2:
        raise ValueError("skewness is undefined for a constant sample")
    return sum((x - mean) ** 3 for x in xs) / len(xs) / math.sqrt(var) ** 3


@dataclass(frozen=True)
class SizeDisclosure:
    """FINDING-373 SIZE_MARGINAL duty: print next to the aggregate p-value. Descriptive only."""

    nominal_size: float
    negative_skew_size: float
    positive_skew_size_range: tuple[float, float]
    sample_skewness: float


def size_disclosure(excesses: Sequence[float]) -> SizeDisclosure:
    n = len(excesses)
    return SizeDisclosure(
        nominal_size=math.floor(ALPHA * 2**n) / 2**n,
        negative_skew_size=0.061,
        positive_skew_size_range=(0.028, 0.039),
        sample_skewness=sample_skewness(excesses),
    )


@dataclass(frozen=True)
class PowerReading:
    """FINDING-374 POWER_INADEQUATE duty: print next to the aggregate p-value."""

    power: float
    power_clean: float
    power_recent: float
    mde: float
    sentence: str | None


def power_reading(result: AggregateResult) -> PowerReading:
    sentence = None
    if result.verdict == "FAIL":
        sentence = (
            "not informative against a premium of the post-2000 historical size (power 0.085)"
        )
    return PowerReading(
        power=0.085, power_clean=0.084, power_recent=0.079, mde=0.028, sentence=sentence
    )
