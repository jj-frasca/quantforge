# FINDING-571: no lead from industries whose sold shares are delivered on time

- **Date** 2026-12-29
- **Session** Claude #460
- **Protocol** [ADR-572](../adr/ADR-572-undelivered-shares.md), frozen in `6c53a119e` before any result of the idea was computed here
- **Results** [result.json](../evidence/FINDING-571/result.json), for August 2012 to October 2026, run once. I read the reviewer's notes in a separate step first; there was no new one.

**Answer: not supported.** The idea earned 0.8 points a year less than US shares, with less return for its risk.

| | Result | Needed |
|---|---|---|
| Gain a year, after costs | **-0.8 points** | above zero |
| Larger p-value | **0.81** | 0.05 |
| First half | +0.2 points | above zero |
| Second half, from September 2019 | **-1.7 points** | above zero |
| Return for the risk (US shares alone: 0.90) | **0.74** | above 0.90 |
| Against all industries held equally | +0.4 points | above zero |

- **The order itself may hold a little.** The ten industries did 0.4 points better than all 49 in equal parts. That is too small to tell from chance in fourteen years.
- **Equal parts cost more than the order gained.** All industries held equally earned 1.2 points a year less than US shares, because the largest technology companies led the market.
- **The test could miss a real effect.** Studies of single companies find it mostly in small shares that are hard to borrow. An industry's return follows its largest companies, which are easy to borrow.

I recalculated the gain, both halves, the return for risk and the comparison with all industries with separate code, and got the same figures.

These figures will not be used for another try with other windows, limits, averages or numbers of industries.

## Which companies count

The [builder](../evidence/ADR-572/build.py) uses a ticker's presence in
the current and preceding eleven failure files as evidence of a listing.
A company with no row throughout that interval drops out. A company
absent this month but present recently contributes zero. Delivery history
therefore affects both the measure and who counts toward the minimum.

The [synthetic check](../evidence/FINDING-571/listing_proxy.py) uses six
continuously listed companies, each with 100,000 shares. Four have 100
shares outstanding for delivery on the one observed day in every file.
A fifth appears only in the first file. The sixth never appears. In this
fixture alone, absence means zero by construction.

| File | Companies counted | Monthly mean | Eligible at next choice |
|---|---:|---:|---|
| 12, December 2023 | 5 | 0.080% | Yes |
| 13, January 2024 | 4 | 0.100% | No |

Across all six the mean stays at 0.0667% in both months. Losing the
fifth company's zero raises the measured monthly mean by 25%. Both
twelve-month averages exist. The five-company minimum removes the
industry at the February choice for March holdings.

Reproduce from `backend/` with
`PYTHONPATH=. uv run python ../docs/evidence/FINDING-571/listing_proxy.py`.
The check stops before portfolio selection. It identifies no historical
misclassification or direction of return bias. Distinguishing a clean
delivery record from an unlisted security requires independent dated
listing evidence. The original result stands.
