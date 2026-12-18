# ADR-475 evidence: stock splits, 2011-06 to 2026-06

- **Date:** 2026-12-17 (session #414; counts updated in #415 after ADR-474 added two trusts)
- **Scope:** share counts and prices only. No portfolio, score or fundamental was read or computed.

## Result

89,062 steps between consecutive ADR-474 marks were examined, over all 805 share classes.

| Outcome | Steps |
|---|---|
| Whole ratio found by share counts and price (`accepted`) | 108 |
| Small ratio found, needs a filing (`review`) | 20 |
| Large move (below 0.7x or above 1.5x) with no ratio | 358 |

`reviewed.json` holds 17 splits with a company filing on sec.gov: nine small ratios from the review
list, and seven splits that the method missed. Four of those were found later, in
ADR-476. The other 11 review entries have no filing here and are **not** treated as splits. Most look
like a share issue or merger in the same months as a price fall.

## Check against yfinance, surviving members only

| Measure | Value |
|---|---|
| Events in yfinance's list with a simple ratio | 104 |
| Found with the same ratio | 97 |
| Whole ratios only | 89 of 92 |
| Accepted splits that yfinance does not list with that ratio | 3 |

- **The three extras have filings.** They are the reverse splits of Alcoa (1-for-3, 2016-10) and DowDuPont
  (1-for-3, 2019-06), which yfinance merges with a separation or omits, and Bio-Techne's 4-for-1
  (2022-11).
- **Four of the seven not found are in `reviewed.json`:** Brown-Forman (2016 and 2018), Duke (2012) and Expedia
  (2011).
- **The other three are not splits.** Alphabet 2014-04 issued a new share class. Hewlett Packard
  Enterprise 2017-04 and Trane 2013-12 were separations.

The rule that supporting families must be a majority was added after this check exposed a false
2-for-1 for RTX in 2020-04. The figures above are therefore not an independent test of that rule.

Sixteen accepted splits belong to classes outside the 2026 snapshot. No second list exists for them.

## Limits

- The date is known only to lie between two marks. A dividend in the same step could be on either basis.
- The 358 large moves are mostly market moves, but they include separations, new share classes and
  special dividends. They are listed in `splits.json` and **must be resolved before any return is used**.
- A missed split smaller than the large-move bounds (5-for-4, say) would not be listed. yfinance shows
  none for surviving members beyond those above.

The added marks put a December 2020 mark inside Aimco's reviewed step, so it now runs from 2020-11 to
2020-12. The test that every reviewed split lies between consecutive marks catches such a move.
Amazon's 20-for-1 of 2022-06 is the 108th accepted split; its marks were missing until ADR-474's alias
fix of the same session.

## Files

| File | Content |
|---|---|
| `build_splits.py` | Rebuilds `splits.json` from the filings ADR-474 downloads |
| `splits.json` | Accepted and review ratios, and large moves with no ratio |
| `reviewed.json` | Splits taken from a company filing, with the link |
