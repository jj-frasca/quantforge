"""Rebuild docs/findings/IDEA-LEDGER.md from the saved results of each batch.

Usage: PYTHONPATH=. uv run python scripts/idea_ledger.py
"""

import json
from pathlib import Path
from typing import Any

from app.research.lab import (
    activists,
    age_demand,
    announcement_days,
    auction_notes,
    bank_offerings,
    before_listing,
    bonds_on_top,
    borrowed_calm,
    buyers_batch,
    calendar_batch,
    calm_attention,
    cash_deals,
    commodity_batch,
    cool_houses,
    countries_in_danger,
    countries_on_top,
    country_batch,
    credit_on_top,
    currencies_and_moods,
    currencies_on_top,
    deals_on_top,
    fed_money,
    filing_batch,
    follow_americans,
    fund_discounts,
    funds_in_january,
    futures_interest,
    gold_on_top,
    industry_batch,
    industry_investment,
    inflation_risk,
    kinds_of_work,
    labour_batch,
    lean_stocks,
    linked_industries,
    loss_swaps,
    month_end_abroad,
    month_end_notes,
    moods_and_votes,
    new_rules,
    news_timing,
    odd_lots,
    option_prices,
    output_batch,
    pay_and_flu,
    plan_discounts,
    producer_prices,
    scarce_fuels,
    share_classes,
    share_owners,
    spac_cash,
    spin_offs,
    split_offs,
    storms_on_top,
    style_batch,
    survey_timing,
    tight_labour,
    timing_batch,
    undelivered_shares,
    volatility_basis,
)
from app.research.lab.idea_ledger import Batch, ledger, render

DOCS = Path(__file__).resolve().parents[2] / "docs"
BATCHES = (
    (
        "Industry rotation",
        "ADR-499-industry-hypothesis-batch",
        industry_batch.REASONS,
        "FINDING-422",
    ),
    (
        "Market timing and sizing",
        "ADR-500-market-timing-batch",
        timing_batch.REASONS,
        "FINDING-423",
    ),
    ("Large companies", "ADR-501-large-company-batch", style_batch.REASONS, "FINDING-424"),
    ("Calendar", "ADR-502-calendar-batch", calendar_batch.REASONS, "FINDING-425"),
    ("SEC filing counts", "ADR-503-filing-count-batch", filing_batch.REASONS, "FINDING-426"),
    (
        "Winners outside the US",
        "ADR-504-large-winners-abroad",
        {"winners_abroad": "Large companies that rose most keep rising in other markets too."},
        "FINDING-427",
    ),
    (
        "Insider buying",
        "ADR-505-insider-buying-industries",
        {"insider_buying": "Managers buy their own shares when they know they are cheap."},
        "FINDING-428",
    ),
    ("Employment", "ADR-506-labour-batch", labour_batch.REASONS, "FINDING-429"),
    (
        "Producer prices",
        "ADR-508-producer-price-batch",
        producer_prices.REASONS,
        "FINDING-430",
    ),
    ("Countries", "ADR-509-country-batch", country_batch.REASONS, "FINDING-431"),
    (
        "Linked industries",
        "ADR-510-linked-industry-batch",
        linked_industries.REASONS,
        "FINDING-432",
    ),
    (
        "Investment",
        "ADR-528-industry-investment-batch",
        industry_investment.REASONS,
        "FINDING-517",
    ),
    (
        "Commodity prices",
        "ADR-529-commodity-price-batch",
        commodity_batch.REASONS,
        "FINDING-518",
    ),
    ("Industrial output", "ADR-530-output-batch", output_batch.REASONS, "FINDING-519"),
    ("Ages of buyers", "ADR-531-age-demand", age_demand.REASONS, "FINDING-520"),
    ("Who buys", "ADR-532-buyers-batch", buyers_batch.REASONS, "FINDING-521"),
    (
        "Announcement days",
        "ADR-533-announcement-days",
        announcement_days.REASONS,
        "FINDING-522",
    ),
    (
        "Forecasters and banks",
        "ADR-534-survey-timing",
        survey_timing.REASONS,
        "FINDING-523",
    ),
    ("Treasury notes", "ADR-535-bonds-on-top", bonds_on_top.REASONS, "FINDING-524"),
    ("Who owns shares", "ADR-536-share-owners", share_owners.REASONS, "FINDING-525"),
    ("Currencies", "ADR-538-currencies-on-top", currencies_on_top.REASONS, "FINDING-527"),
    ("Credit funds", "ADR-540-credit-on-top", credit_on_top.REASONS, "FINDING-529"),
    ("Option prices", "ADR-541-option-prices", option_prices.REASONS, "FINDING-530"),
    ("Merger funds", "ADR-542-deals-on-top", deals_on_top.REASONS, "FINDING-531"),
    ("Month-end notes", "ADR-543-month-end-notes", month_end_notes.REASONS, "FINDING-532"),
    (
        "Month-end notes abroad",
        "ADR-544-month-end-abroad",
        month_end_abroad.REASONS,
        "FINDING-537",
    ),
    (
        "Other countries on top",
        "ADR-546-countries-on-top",
        countries_on_top.REASONS,
        "FINDING-539",
    ),
    ("Gold on top", "ADR-545-gold-on-top", gold_on_top.REASONS, "FINDING-542"),
    ("Treasury auctions", "ADR-548-notes-around-auctions", auction_notes.REASONS, "FINDING-543"),
    (
        "Closed-end funds",
        "ADR-549-closed-end-fund-discounts",
        fund_discounts.REASONS,
        "FINDING-544",
    ),
    ("Expected swings", "ADR-550-volatility-basis", volatility_basis.REASONS, "FINDING-545"),
    ("Funds in January", "ADR-551-funds-in-january", funds_in_january.REASONS, "FINDING-546"),
    ("Who holds futures", "ADR-552-futures-interest", futures_interest.REASONS, "FINDING-547"),
    ("Newspaper counts", "ADR-553-news-timing", news_timing.REASONS, "FINDING-548"),
    (
        "Countries in danger",
        "ADR-554-countries-in-danger",
        countries_in_danger.REASONS,
        "FINDING-549",
    ),
    ("Fuel stocks", "ADR-555-scarce-fuels", scarce_fuels.REASONS, "FINDING-551"),
    ("Net liquidity", "ADR-556-fed-money", fed_money.REASONS, "FINDING-552"),
    ("Borrowed calm", "ADR-557-borrowed-calm", borrowed_calm.REASONS, "FINDING-553"),
    ("Moods and votes", "ADR-558-moods-and-votes", moods_and_votes.REASONS, "FINDING-554"),
    ("Page views", "ADR-559-calm-attention", calm_attention.REASONS, "FINDING-555"),
    (
        "Pay taxes",
        "ADR-560-growing-pay",
        {"growing_pay": pay_and_flu.REASONS["growing_pay"]},
        "FINDING-556",
    ),
    (
        "Flu",
        "ADR-561-little-flu",
        {"little_flu": pay_and_flu.REASONS["little_flu"]},
        "FINDING-557",
    ),
    (
        "New rules",
        "ADR-562-new-rules",
        new_rules.REASONS,
        "FINDING-559",
    ),
    (
        "Goods in stock and orders",
        "ADR-563-lean-stocks",
        lean_stocks.REASONS,
        "FINDING-560",
    ),
    (
        "Following Americans abroad",
        "ADR-564-follow-americans",
        follow_americans.REASONS,
        "FINDING-561",
    ),
    (
        "House prices abroad",
        "ADR-565-cool-houses",
        cool_houses.REASONS,
        "FINDING-562",
    ),
    (
        "Cheap currencies",
        "ADR-566-cheap-currencies",
        {"cheap_currencies": currencies_and_moods.REASONS["cheap_currencies"]},
        "FINDING-563",
    ),
    (
        "Gloomy consumers",
        "ADR-567-gloomy-consumers",
        {"gloomy_consumers": currencies_and_moods.REASONS["gloomy_consumers"]},
        "FINDING-564",
    ),
    (
        "Outside investors in closed-end funds",
        "ADR-568-activists-arrive",
        activists.REASONS,
        "FINDING-565",
    ),
    (
        "Kinds of work",
        "ADR-569-kinds-of-work",
        kinds_of_work.REASONS,
        "FINDING-567",
    ),
    (
        "Scarce workers",
        "ADR-570-scarce-workers",
        tight_labour.REASONS,
        "FINDING-568",
    ),
    (
        "Inflation risk",
        "ADR-571-hurt-by-inflation",
        inflation_risk.REASONS,
        "FINDING-569",
    ),
    (
        "Undelivered shares",
        "ADR-572-undelivered-shares",
        undelivered_shares.REASONS,
        "FINDING-571",
    ),
    (
        "Odd lots",
        "ADR-574-odd-lots-in-buyback-offers",
        odd_lots.REASONS,
        "FINDING-573",
    ),
    (
        "Spin-offs",
        "ADR-575-spin-offs",
        spin_offs.REASONS,
        "FINDING-574",
    ),
    (
        "Discounts on new shares",
        "ADR-576-plan-discounts",
        plan_discounts.REASONS,
        "FINDING-575",
    ),
    (
        "Savings banks' share offerings",
        "ADR-577-bank-offerings",
        bank_offerings.REASONS,
        "FINDING-576",
    ),
    (
        "The cheaper of two share classes",
        "ADR-578-share-classes",
        share_classes.REASONS,
        "FINDING-577",
    ),
    (
        "Cash kept in blank-cheque companies",
        "ADR-579-spac-cash",
        spac_cash.REASONS,
        "FINDING-579",
    ),
    (
        "Cash kept in cash takeovers",
        "ADR-580-cash-deals",
        cash_deals.REASONS,
        "FINDING-580",
    ),
    (
        "Small holders in split-off offers",
        "ADR-581-split-offs",
        split_offs.REASONS,
        "FINDING-581",
    ),
    (
        "Selling funds at a loss for the tax saving",
        "ADR-583-loss-swaps",
        loss_swaps.REASONS,
        "FINDING-582",
    ),
    ("Catastrophe bonds", "ADR-584-storms-on-top", storms_on_top.REASONS, "FINDING-583"),
    (
        "New preferred shares before their listing",
        "ADR-585-before-the-listing",
        before_listing.REASONS,
        "FINDING-584",
    ),
)


# Supported ideas that had a stricter test of their own (ADR-511, ADR-537, ADR-547).
FOLLOW_UPS = {
    "partners_year": "FINDING-433",
    "bonds_in_trend": "FINDING-526",
    "month_end_abroad": "FINDING-540",
}


def _follow_ups(evidence: Path, supported: list[str]) -> dict[str, bool]:
    """Whether each supported idea that had a stricter test passed it."""
    passed = {}
    for idea in supported:
        if idea in FOLLOW_UPS:
            saved = json.loads((evidence / FOLLOW_UPS[idea] / "result.json").read_text())
            passed[idea] = saved["holds_up"] if "holds_up" in saved else saved["supported"]
    return passed


# The name of the main p-value differs between batches.
MAIN_P = ("p_vs_market", "p_vs_us", "p_vs_both", "p_value")


def _screen(folder: Path, idea: str) -> dict[str, Any]:
    """The first stage, or the whole result of a batch or single `idea` that looked only once."""
    once = folder / "result.json"
    saved: dict[str, Any] = json.loads(
        (once if once.exists() else folder / "screen.json").read_text()
    )
    saved = saved.get("look", saved)
    if "ideas" in saved:
        rows = [
            {
                "name": name,
                "family": name,
                "p": max(
                    next(result[key] for key in MAIN_P if key in result),
                    result.get("p_vs_matched", 0.0),
                    result.get("p_sharpe", 0.0),
                ),
            }
            for name, result in saved["ideas"].items()
        ]
        supported = [name for name, result in saved["ideas"].items() if result["supported"]]
        passed = _follow_ups(folder.parent, supported)
        return {
            "results": rows,
            "survivors": [],
            "supported": supported,
            "leads": [name for name in supported if saved["ideas"][name].get("lead")],
            "overturned": [name for name, held_up in passed.items() if not held_up],
            "held_up": [name for name, held_up in passed.items() if held_up],
        }
    if single := saved.get("together", saved if "p_vs_market" in saved else None):
        p = max(single["p_vs_market"], single.get("p_vs_large", 0.0))
        return {"results": [{"name": idea, "family": idea, "p": p}], "survivors": []}
    return saved["screen"] if once.exists() else saved


# Keep the historical trial count and original receipt even when an input is contradicted.
DISPUTES = {
    "FINDING-581": "Disputed [Cummins exchange ratio](FINDING-581-split-offs.md)",
}


def load(docs: Path = DOCS) -> list[Batch]:
    batches = []
    for title, protocol, reasons, finding in BATCHES:
        folder = docs / "evidence" / finding
        confirmed = folder / "confirm.json"
        batches.append(
            Batch(
                title=title,
                dispute=DISPUTES.get(finding),
                protocol=f"../adr/{protocol}.md",
                reasons=reasons,
                screen=_screen(folder, next(iter(reasons))),
                confirm=json.loads(confirmed.read_text()) if confirmed.exists() else None,
            )
        )
    return batches


# Metadata only for the short-rate attempt. Never load its quarantined receipt, even for counts.
def build(docs: Path = DOCS) -> str:
    return render(load(docs), include_rate_attempt=True)


def build_json(docs: Path = DOCS) -> str:
    return ledger(load(docs), include_rate_attempt=True).model_dump_json(indent=1) + "\n"


if __name__ == "__main__":
    (DOCS / "findings" / "IDEA-LEDGER.md").write_text(build())
    (DOCS / "findings" / "idea-ledger.json").write_text(build_json())
