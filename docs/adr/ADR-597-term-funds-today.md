# ADR-597: what closed-end funds with an ending date pay today

- **Date** 2026-12-30
- **Status** RETIRED UNSCORED on 2026-12-30, before any fund page, fund filing or price was opened. The rules below stand as fixed (SHA-256 of the fixed text `e7cf89206497e7d806666db1a8fe3e820983b1ea20007d465998c4bdc633fd08`).
- **Cleared by** the director's note of 17:20 UTC, for this screen only. No history, no returns.

## Question

Some closed-end funds plan to end on a stated date and pay holders the asset value. Do enough of them, priced below asset value today, offer at least 2 % a year after costs?

## What I have already seen

A web-search summary named two funds, BSTZ and BMEZ, with their discounts in mid-2026. Those figures are not used. The funds stay in or out by the rules below. The director's example fund ends in 2031, which is outside the window.

## Rules

1. **As of** the finished session of 29 December 2026. No other day.
2. **Funds:** US-listed closed-end management companies whose latest prospectus or yearly or half-yearly report states an ending date from 30 December 2026 to 29 December 2028. A planned offer for all shares
   at asset value on such a date counts too. Listed common shares only. A date that the fund may extend still counts, and the extension is recorded.
3. **Finding them:** SEC full-text search over N-CSR, N-CSRS and N-2 forms filed from 1 July 2025 to 29 December 2026, with four wordings, each paired with "2027" and "2028": "will terminate on or about", "termination date",
   "limited term" and "term trust". Every filer with a hit is listed. The filing's own words decide. Discounts play no part. A fund that cannot be decided stays on the list as UNKNOWN.
4. **Price and asset value:** both from the fund sponsor's own public page, both dated 29 December 2026. The sponsor's terms must clearly allow this use: reading by an AI tool, keeping the two figures, and publishing
   a result computed from them. Silence is not permission. If any part fails, the fund is UNKNOWN. No vendor, no broker quotes, and no gap from an older report.
5. **Terms read for each fund:** who may extend the date and by how long, votes, the lowest fund size for an offer, cancelling an offer, delayed payouts, costs of closing, and tax.
6. **Conditional gain:** asset value less 0.25 %, divided by price plus 0.25 %, less one. This is raised to the power of one over the years left. It assumes that asset value does not change. It is not an expected return.
   For a date that can be extended, the longest allowed extension is used as the main figure, and the stated date is shown beside it. With no limit on the extension, the fund is not eligible.
7. **Comparator limit:** the gain is only what the closing gap adds to the fund's own assets. It says nothing about beating an index fund.

## Decision

- **Pass:** at least three eligible funds with both figures, and a median conditional gain of 2 % a year or more.
- **Too little cover:** fewer than three, or any fund that ends in the window is missing from the list for a reason that depends on price. Retired unscored.
- **Below 2 %:** failed.
- **Order of work:** sponsors' terms first, then the list, then prices. If the terms leave fewer than three possible sponsors, or no sponsor clearly allows the use, I stop before reading any price.
- No second source, date, window or wording. A pass allows nothing but a new request.

## Outcome

Rule 4 stopped the work. I tried the terms of use of ten large sponsors on 30 December 2026, and none clearly allows an AI tool to read, keep and publish results from its figures.

| Sponsor | What the terms say |
|---|---|
| BlackRock | No robots or other automatic devices, and personal use only |
| First Trust | One paper copy of limited parts; nothing may be passed on without permission |
| DoubleLine | Viewing only; no copying or publishing without written permission |
| RiverNorth | Says nothing on copying, robots or AI |
| Nuveen, Franklin Templeton, Morgan Stanley (Eaton Vance), PIMCO, Invesco, abrdn | Not read: the page refused, was missing or did not load |

- **Nothing is known about today's gaps.** This is not a result against the idea.
- **No idea is added to the [ledger](../findings/IDEA-LEDGER.md),** because nothing was tested.
- **A person can still look.** Funds show price and asset value on their own pages for a visitor. The gap, less costs, divided by the years left is the figure to compare with a Treasury note of the same length.
  Read first whether the fund may extend its date.
- **Look again only if** a source that clearly allows this use shows both figures for the same day. SEC filings do not: they give both figures only at the end of a reporting period.
