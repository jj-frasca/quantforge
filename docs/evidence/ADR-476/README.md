# ADR-476 evidence: separations, 2011-06 to 2026-06

- **Date:** 2026-12-17 (session #414; counts updated in #415 after ADR-474 added two trusts)
- **Scope:** prices and filed ratios only. No portfolio, score or fundamental was read or computed.

## Result

| | Count |
|---|---|
| Distributions with a ratio stated in a linked filing | 126 |
| Parent not held over that month (it had just left the index) | 2 |
| Priced values (one per parent class and company received) | 124 |
| &nbsp;&nbsp;two fund families agree on the price | 112 |
| &nbsp;&nbsp;one family | 9 |
| &nbsp;&nbsp;one price, neighbour rule not met or rounding band above 0.5 % | 2 |
| &nbsp;&nbsp;price from the parent's own filing (`filing`) | 1 |
| Steps between marks that they correct | 119 |

The one `filing` price is Technip Energies (TechnipFMC, 2021-02). It is listed only in Paris, so no fund
in the corpus prices it. TechnipFMC's 10-Q for 2021-03-31 carries its 82.3 million retained shares at
$1,249.0 million at quoted prices, which is $15.18 a share. `distributions.json` allows such a price only
in the named month and only when no fund price exists.

## Check against yfinance, surviving members only

yfinance publishes an adjustment factor for each separation, taken from market prices. The value found
here uses a filed ratio and a fund's price at month-end. The two do not share an input.

| Measure | Value |
|---|---|
| Steps with both | 69 |
| Value as a share of the total agrees within 1 point | 41 |
| Agrees within 3 points | 62 |

The comparison days differ by up to a month, so exact agreement is not expected. The two largest
differences come from yfinance's list: it has no factor for TripAdvisor (Expedia, 2011-12), and the factor
for Ventas (2015-08) is inverted.

In every step, the parent's change plus the value received lies between 0.75 and 1.4. The furthest from 1
are Ingersoll Rand in March 2020 (0.78) and Howmet from March to September 2020 (1.34).

## Sara Lee, 2012-06 (session 416, from the outside reviewer's sources)

After the close on 2012-06-28 each old share received one CoffeeCo share, which merged one for one into
D.E Master Blenders 1753, and $3.00 in cash; the parent then did a 1-for-5 reverse split before the open
on 06-29 and became Hillshire Brands. Three tables hold the three legs, each once: the split in ADR-475
`reviewed.json`, the DEMB share here, and the $3.00 in ADR-477 `reviewed.json` ($15 per final share).
TIAA ($11.2756) and Vanguard ($11.2743) price DEMB on 2012-06-30 under two printed names, so a
distribution may list `child_aliases`. Per old share: $28.99 / 5 + $11.28 + $3.00 = $20.07, against
$20.90 in May. The split also put SLE's 2011-06 dividend on the final basis (it was $0.1156 per old
share in the table, now $0.578).

## Found on the way

Pricing the separations exposed four reverse splits that ADR-475 had missed because a separation hid
them: ITT (2011), Windstream (2015), Aimco (2020) and Honeywell (2026). They are now in its
`reviewed.json` with filings.

## Open

- **Approximate ratios.** International Paper / Veritiv and General Electric / Wabtec use the ratio announced
  before the distribution. Starwood / Interval Leisure assumes one Vistana share per Starwood share.
- **Cash.** Dr Pepper's $103.75 per share (2018-07) and Aimco's special dividend (2020-11) are dividends,
  handled in ADR-477's `reviewed.json`. So is the $10.50 Computer Sciences paid with the CSRA separation
  (2015-11), of which CSRA paid $8.25: that part is not yet counted anywhere.
- **Not proven complete** for departed members. After these corrections, the large falls left in ADR-475's list
  were read by eye. They look like market moves, apart from Dr Pepper.

## Files

| File | Content |
|---|---|
| `distributions.json` | Parent, month, company received, ratio and filing. Entered by hand |
| `build_separations.py` | Prices each one from the filings ADR-474 downloads |
| `separations.json` | Value received per old share, for every step between marks |
