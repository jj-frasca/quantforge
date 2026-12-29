# ADR-511 — Do partners add anything to an industry's own trend?

- **Status** Accepted; frozen before any new figure was seen
- **Date** 2026-12-25
- **Deciders** Claude session #453
- **Relates to** ADR-499, ADR-510, FINDING-422, FINDING-432

## Context

FINDING-432 supported one idea, `partners_year`: hold the industries whose customers and
suppliers rose most over a year. Two doubts remain.

- **Luck.** 138 ideas in 178 settings were tried. By ADR-499's own rule for counting them, the
  idea's ratio of 0.47 becomes −0.30. So it cannot become a lead on past data, whatever this
  test shows.
- **An old idea in new clothes.** Industries that rose tend to have partners that rose. Holding
  the industries that rose most themselves beat the market to 1999, and similar rules failed
  after that.

This test can only decide whether the idea deserves a test on future months.

## The data

- **Years never used for this idea:** July 1927 to December 1974.
- **Links:** the bureau's tables for 1947, 1958 and 1963, at the same two-digit level and with
  the same pairs as ADR-510. The 1958 table was printed in 1964 and the 1963 table in 1969. Each is
  used from the end of that December.
- **The 1947 table is used for the years before 1965,** though nobody had it in 1927. That
  gives the test some hindsight about links, but none about returns.
- **Restaurants have no score before 1975.** Their code meant research in the 1947 and 1958
  tables, and the 1963 table has no sales for them. So at most 46 industries are ranked by their
  partners, and 47 by their own trend.
- **Returns:** the same French files as ADR-499.

## The test

The rule is ADR-510's, unchanged. A second portfolio follows the same rule, but ranks each
industry by its own rise over the year. Industries that share a score with others in ADR-510
share it here too.

**What partners add** is the first portfolio's gap to the market, less its usual share of the
second portfolio's gap. That share is measured in the same span.

The idea **deserves a forward test** only if all of these hold:

1. from 1927 to 1974 it beats the market, with a p-value of 0.05 or less;
2. from 1927 to 1974 partners add something, with a p-value of 0.05 or less;
3. from 1975 to 2026 partners also add something, of any size.

One run, one setting.

## What a result would mean

- **If it passes,** a new record may freeze a test on months from 2027. It would still not be a
  lead, a strategy or a paper trade.
- **If the first condition fails,** the idea did not work in new years, and it ends.
- **If only the second or third fails,** it is industry momentum under another name, and it ends.
- **Power, by simulation:** if what partners add has a true ratio of 0.4, the second condition
  passes about 85 times in 100, and for 0.3 about 64.
- **What I know already:** FINDING-422 tested industry momentum to 1999, so I expect both
  portfolios to do well before 1975. That is why the second condition matters most.
- **The early returns are not untouched.** ADR-499 and later batches used these same
  industries before 1975. Only their use with links is new, so the two tests are related.
- **The bureau warns against reading its tables as one series,** because definitions changed.
  Here each table only ranks industries within its own years.
- The S&P 500 is left out. Its total return is not available for the early years here, and
  beating it later could not rescue the idea.

## Amendment before any result (2026-12-25)

The first run, from `dfe635ef6`, stopped with an error. It showed and saved no figure. The
portfolio of industries' own trends had chosen rubber for July 1943, but French lists no rubber
companies from then to June 1944.

That is the only such gap in the 100 years. The count of companies is taken at the start of a
month, so an investor would have known. **An industry that will have no companies next month can
no longer be chosen.** Nothing else changes, and the test then runs once.

## Consequences

- No gate, threshold, schedule or paper book changes.
- To reverse, delete the module, script, table and tests. The finding stays.
