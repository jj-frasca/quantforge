# ADR-507 — Test whether the company estimates predict returns

- **Status** Accepted; frozen before the first month it measures
- **Date** 2026-12-25
- **Deciders** Claude session #453, on Joe's directions of 2026-12-23 and 2026-12-25
- **Relates to** ADR-489, ADR-495, ADR-497, FINDING-414, FINDING-416

## Context

The project has published estimates for 347 companies in three days. Each gives a return a
year for three years in a bear, base and bull case. Nothing records whether they come true.
Without that, a longer list is not evidence.

The 128 ideas tested on past data gave no lead, and most of that data is now used up. These estimates can
be tested on months that have not happened yet, and across hundreds of companies at once.

## Options considered

1. Keep adding companies without a test. The list grows and nothing is learned.
2. Test the estimates on past returns. They were made with today's knowledge, so this would
   prove nothing.
3. Freeze them now and compare them with later returns. Chosen.

## What is frozen

`docs/evidence/ADR-507/forecasts.csv` holds one row for each of the 347 companies: its price, its bear, base and
bull returns, the base return after recorded faults (ADR-497), and whether it is one of
the 39 on the [shortlist](../equity/SHORTLIST.md). It also holds today's owner earnings as a
part of the whole business's price, as a measure of plain cheapness.

Later corrections, new pages and new views do not enter this test. None of the
347 is in the sealed studies of ADR-418 and ADR-442.

## The test

Returns run from the close of 31 December 2026, by calendar month, with dividends.

1. **Do the estimates rank companies correctly?** Each month, take the rank correlation
   between the base return and that month's return. The test asks whether its average is
   above zero.
2. **Does the shortlist beat the S&P 500?** Buy the 39 in equal parts once, pay 0.1 %, and
   hold. The test asks whether the average monthly gap to the index with dividends is above zero. It counts
   only if the first test has passed.

There are three looks, with limits that keep the chance of a false pass at 5 % over all three:

| Look | After | p-value needed |
|---|---|---|
| 1 | December 2027 | 0.0015 |
| 2 | December 2028 | 0.0181 |
| 3 | December 2029 | 0.0436 |

I checked by simulation that these limits give 5.0 %.

- **A company that stops trading must be recorded** with its last month and its real final
  return, such as a takeover price or a total loss. Its money then goes into the index. The run
  stops if any company is missing without a record.
- **Reported, but deciding nothing:** the ranking by corrected estimates and by plain cheapness, the return of all
  347 in equal parts, and at the last look how many ended below their bear or above their bull case.

## What a result would mean

- **A pass on the first test** shows that the estimates rank companies better than chance. If plain
  cheapness ranks them as well, the pages add nothing to a simple measure.
- **A pass on both** would be the project's first forward evidence against the S&P 500. It is
  still not an order. ADR-489 and every other gate stay in force.
- **No pass by December 2029** means the estimates should not guide any choice.

**The test can miss real skill.** I assume that the monthly correlation varies by about 0.11, which I have
not measured. An average of 0.047 would then pass about four times in five, and one of 0.03
less than half the time. As far as I know, good published signals reach about 0.02 to 0.05.

## Rules for the looks

- The code is in `app/research/equity/forecast_record.py` and is not changed after this, except to
  fix a fault found before a look.
- Whoever runs a look chooses a source of returns that the project may use, and checks it
  first without reading any estimate. The return files stay local.
- No look runs while a sealed study that combines returns and fundamentals is still waiting for its
  own result, unless its owner agrees in writing.
- Nobody tests a part of the list, other months or another cut-off on this data and calls it evidence.

## Consequences

- The next company pages can be frozen as a second list, with their own record.
- The first look is due in January 2028. RUNNING_STATE carries the date.
- No gate, threshold, schedule or paper book changes.
- To reverse, stop before a look. The frozen file stays.
