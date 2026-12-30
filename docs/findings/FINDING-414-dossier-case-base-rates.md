# FINDING-414: The dossiers' bad cases are not rare

> **Corrected on 2026-12-30.** This history counts growth that companies bought as if it were free. With its cost counted, about one in three
> did as well as a typical base case, not 45 %, so the base cases do lean hopeful. See
> [FINDING-601](FINDING-601-base-cases-without-bought-growth.md).

**Read every stress case as a likely outcome, not a remote one.** Among US-listed companies with similar
cash margins, about one in three did as badly over three years as a typical dossier's stress case, and
about one in four did as badly as its bear case. The base cases show no clear lean: about 45 % of
companies did at least as well.

The method was fixed in [ADR-492](../adr/ADR-492-dossier-case-base-rates.md) before any data was downloaded.
It uses SEC filings only, and no prices or returns.

## What was compared

Each case assumes some growth and a final margin. Together they say how much larger or smaller owner earnings
will be in three years. I compared that with 11,053 three-year stretches from 2,967 companies, starting
in 2010 to 2022. Each case is compared only with companies that began in the same margin band.

| Case | Dossiers | Median assumed owner earnings after three years, today = 1 | Share of history that did as well (base, bull) or as badly (bear, stress) | Middle half of dossiers |
|---|---|---|---|---|
| Bull | 72 | 1.49 | 28 % did as well | 23 % to 32 % |
| Base | 72 | 1.15 | 45 % did as well | 39 % to 50 % |
| Stress | 68 | 0.77 | 35 % did as badly | 30 % to 41 % |
| Bear | 72 | 0.58 | 26 % did as badly | 21 % to 30 % |

Readings set in advance:
- **Base cases:** 45 % is inside the 40 % to 60 % range that means no sign of a lean. It is in the lower half.
- **Stress cases:** 35 % is above the 25 % line, so a stress outcome is common. That holds for 57 of 68 dossiers.

## At today's prices (not planned in advance)

This holds each base case's exit multiple and asks how often companies grew enough to earn a given return.

- For the median dossier, 50 % of comparable companies grew enough to beat an 8 % index. 62 % grew enough to return the money paid.
- The highest figure is Progress Software at 64 %. Only 36 of 72 are above 50 %.
- The lowest are Harmony (18 %), Interparfums (25 %), RH (31 %), Ingredion (32 %) and Scholastic (37 %).

So the dossiers as a group are close to an even bet against the index. They are not a list of bargains.
A company above 50 % is not a buy either: these figures say nothing about its own prospects.

## Base cases that ask for the most

| Company | Owner earnings after three years, today = 1 | Share of history that did as well |
|---|---|---|
| RH | 2.06 | 27 % |
| SPS Commerce | 1.33 | 29 % |
| Veracyte | 1.37 | 32 % |
| Enerpac | 1.28 | 32 % |
| ACI Worldwide | 1.25 | 34 % |
| Willdan | 1.31 | 35 % |

These need more evidence at their next review than the others.

## How far to trust it

- **A quarter of the stretches have no end figure**, because the company was bought, failed, or changed how it
  reports. If all of them had done worse than the case, the base figure would be 34 %. If all had done
  better, it would be 58 %. The first reading would be "hopeful", so "no lean" is not proven.
- **The start year matters.** The median base figure runs from 37 % for stretches starting in 2020 to 58 % for 2018.
- **Growth by buying other companies counts as growth.** That makes history look better than most dossiers, which assume none.
- **My companies were chosen for good scores and low prices.** The market may know why they are cheap, so they
  may do worse than companies picked only by margin.
- **The exit multiple is held still** in the price section. In practice it falls when earnings do, which makes bad
  outcomes worse than shown.
- **Four dossiers are left out:** Collegium, eGain, Energy Recovery and Zumiez start outside the 2 % to 40 % range.

## What changes

- The dossier index now tells readers how common stress and bear outcomes are.
- New dossiers compare their base case with this history before it is published.
- No published case, input or view was changed.

## Reproduce

From `backend/`:

```sh
PYTHONPATH=. uv run python scripts/dossier_base_rates.py report ../docs/evidence/ADR-492/windows.json.gz /tmp/report.json
```
