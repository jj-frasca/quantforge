"""One line for every pre-registered idea, kept or rejected, built from the saved results."""

import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any, Literal

from pydantic import BaseModel

from app.research.lab.industry_batch import SCREEN_ALPHA, can_lead


@dataclass(frozen=True)
class Batch:
    title: str
    protocol: str
    reasons: Mapping[str, str]
    screen: Mapping[str, Any]
    confirm: Mapping[str, Any] | None
    dispute: str | None = None


@dataclass(frozen=True)
class Line:
    idea: str
    reason: str
    settings: int
    screen_p: float
    confirm_p: float | None
    outcome: str


Verdict = Literal["rejected", "supported", "lead", "waiting", "disputed", "quarantined"]


class LedgerIdea(BaseModel):
    """One idea as the dashboard shows it. A withheld p-value is null."""

    name: str
    reason: str
    settings: int
    screen_p: float | None
    later_p: float | None
    outcome: str
    verdict: Verdict


class LedgerBatch(BaseModel):
    title: str
    protocol: str
    ideas: list[LedgerIdea]


class Ledger(BaseModel):
    ideas: int
    settings: int
    batches: list[LedgerBatch]


def _outcome(batch: Batch, name: str, screen_p: float) -> tuple[str, float | None]:
    if batch.dispute:
        return batch.dispute, None
    if name in batch.screen.get("overturned", ()):
        return "Supported once, then failed a stricter test", None
    if name in batch.screen.get("held_up", ()):
        return "**Supported twice**, not yet a lead", None
    if name in batch.screen.get("leads", ()):
        return "**Lead**, still to be repeated on new data", None
    if name in batch.screen.get("supported", ()):
        return "**Supported**, not yet a lead", None
    if name not in batch.screen["survivors"]:
        if screen_p > SCREEN_ALPHA:
            return "Rejected", None
        looked_once = "supported" in batch.screen
        return (
            "Rejected, though its p-value met the limit"
            if looked_once
            else "Met the limit, no place left"
        ), None
    if name not in (
        can_lead(batch.screen) if batch.confirm is None else batch.confirm["adjusted_p"]
    ):
        return "Passed the screen, but not after counting every setting tried", None
    if batch.confirm is None:
        return "Waiting for its one test on later data", None
    outcome = "**Lead**" if name in batch.confirm["leads"] else "Failed on later data"
    return outcome, batch.confirm["adjusted_p"][name]


def lines(batch: Batch) -> list[Line]:
    """Each idea with its best setting, in the order the ideas were registered."""
    tested: dict[str, list[Mapping[str, Any]]] = {}
    for result in batch.screen["results"]:
        tested.setdefault(result["family"], []).append(result)
    if set(tested) != set(batch.reasons):
        raise ValueError(f"{batch.title}: tested ideas and registered ideas differ")
    out = []
    for idea, reason in batch.reasons.items():
        results = tested[idea]
        best = min(results, key=lambda result: result["p"])
        outcome, confirm_p = _outcome(batch, best["name"], best["p"])
        out.append(Line(idea, reason, len(results), best["p"], confirm_p, outcome))
    return out


def render(batches: Sequence[Batch], *, include_rate_attempt: bool = False) -> str:
    ideas = sum(len(batch.reasons) for batch in batches)
    settings = sum(len(batch.screen["results"]) for batch in batches)
    note = ""
    if include_rate_attempt:
        ideas += 1
        settings += 1
        note = (
            "[ADR-518](FINDING-446-short-rate-sensitivity.md) counts as one frozen idea and "
            "one executed trial. Its evidence is quarantined pending source qualification. "
            "No performance comparison, screen decision or promotion is permitted."
        )
    parts = [
        "# Idea ledger",
        "",
        "Every idea fixed in advance, with what happened to it. Built by "
        "`scripts/idea_ledger.py` from the saved results; do not edit by hand.",
        "",
        f"This ledger counts {ideas} ideas in {settings} settings.",
        "",
        "Two-stage batches are screened on data to 1999. At most five ideas go on to one test on data "
        f"from 2000. The screen needs a p-value of {SCREEN_ALPHA} or less, and the later test needs "
        "0.05 after adjusting for the number of ideas tested there. Some had one test on their "
        "whole span instead: SEC filings, which start in 1998, employment, which starts in 1990, "
        "producer prices, countries, linked industries, investment, commodity prices, output, who buys, forecasters and banks, Treasury notes, who owns shares, currencies, credit funds, option prices, other countries on top, gold, closed-end funds in January, newspaper counts, countries in danger, net liquidity, borrowed calm, pay taxes, new rules, goods in stock and orders, trades of Americans abroad, house prices abroad, cheap currencies, gloomy consumers, outside investors in closed-end funds, kinds of work, scarce workers, inflation risk, undelivered shares, odd lots, spin-offs, discounts on new shares, bank offerings, share classes, blank-cheque companies, cash takeovers, split-off offers, funds sold at a loss, catastrophe bonds, new preferred shares, and "
        "three single ideas, winners outside the US, insider buying and the ages of buyers. Announcement days, merger funds, month-end notes, Treasury auctions, closed-end funds, expected swings, holders of futures, fuel stocks, moods and votes, page views and flu were tested only on the years after each paper's own data. Those needed 0.05 after the same "
        "kind of adjustment. An idea that passed is called supported. It becomes a lead only after "
        "a new test against the S&P 500 that counts every idea tried, or if its one test already "
        "counted them all and its plan said so.",
        "",
        *([note, ""] if note else []),
        "| Batch | Ideas | Settings | Met the screen's limit | Leads |",
        "|---|---|---|---|---|",
    ]
    tables = []
    for batch in batches:
        rows = lines(batch)
        met = str(sum(row.screen_p <= SCREEN_ALPHA for row in rows))
        leads = "not tested yet" if batch.confirm is None else str(len(batch.confirm["leads"]))
        if not can_lead(batch.screen):
            leads = str(len(batch.screen.get("leads", ())))
        if batch.dispute:
            met = leads = "disputed"
        parts.append(
            f"| [{batch.title}]({batch.protocol}) | {len(rows)} | "
            f"{sum(row.settings for row in rows)} | {met} | {leads} |"
        )
        tables += [
            "",
            f"## {batch.title}",
            "",
            "| Idea | Why it might work | Settings | Screen p | Later p, adjusted | Outcome |",
            "|---|---|---|---|---|---|",
        ]
        tables += [
            f"| {row.idea.replace('_', ' ')} | {row.reason} | {row.settings} | "
            f"{'withheld' if batch.dispute else f'{row.screen_p:.4f}'} | "
            f"{'' if row.confirm_p is None else f'{row.confirm_p:.2f}'} | {row.outcome} |"
            for row in rows
        ]
    if include_rate_attempt:
        parts.append(
            "| [Short-rate sensitivity](../adr/ADR-518-industry-short-rate-sensitivity.md) "
            "| 1 | 1 | withheld | ineligible |"
        )
        tables += [
            "",
            "## Short-rate sensitivity",
            "",
            "| Idea | Why it might work | Settings | Screen p | Later p, adjusted | Outcome |",
            "|---|---|---|---|---|---|",
            "| rate sensitivity | Industries may pass funding changes through with a delay. "
            "| 1 | withheld | withheld | Quarantined |",
        ]
    return "\n".join([*parts, *tables]) + "\n"


def _verdict(batch: Batch, outcome: str) -> Verdict:
    if batch.dispute:
        return "disputed"
    if outcome.startswith("Waiting"):
        return "waiting"
    if outcome.startswith("**Lead**"):
        return "lead"
    return "supported" if outcome.startswith("**Supported") else "rejected"


def _plain(text: str) -> str:
    """Markdown bold and links as plain text."""
    return re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text).replace("**", "")


def ledger(batches: Sequence[Batch], *, include_rate_attempt: bool = False) -> Ledger:
    """The same lines as `render`, for the dashboard (ADR-589)."""
    out = [
        LedgerBatch(
            title=batch.title,
            protocol=batch.protocol.rsplit("/", 1)[-1].removesuffix(".md"),
            ideas=[
                LedgerIdea(
                    name=row.idea.replace("_", " "),
                    reason=row.reason,
                    settings=row.settings,
                    screen_p=None if batch.dispute else row.screen_p,
                    later_p=row.confirm_p,
                    outcome=_plain(row.outcome),
                    verdict=_verdict(batch, row.outcome),
                )
                for row in lines(batch)
            ],
        )
        for batch in batches
    ]
    if include_rate_attempt:
        out.append(
            LedgerBatch(
                title="Short-rate sensitivity",
                protocol="ADR-518-industry-short-rate-sensitivity",
                ideas=[
                    LedgerIdea(
                        name="rate sensitivity",
                        reason="Industries may pass funding changes through with a delay.",
                        settings=1,
                        screen_p=None,
                        later_p=None,
                        outcome="Quarantined",
                        verdict="quarantined",
                    )
                ],
            )
        )
    ideas = [idea for batch in out for idea in batch.ideas]
    return Ledger(ideas=len(ideas), settings=sum(i.settings for i in ideas), batches=out)
