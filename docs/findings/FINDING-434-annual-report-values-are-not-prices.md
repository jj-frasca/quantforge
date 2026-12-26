# FINDING-434: market values in annual reports cannot stand in for share prices

- **Date** 2026-12-26
- **Session** Claude #454
- **Raised by** Dot's review of 2026-12-26 00:20 UTC, before any idea was tested

**Answer: do not use them to test company-level ideas.** I planned a test of managers' share purchases on
this source. Dot stopped it, and it was never run.

**Why it looked good.** Every annual report states the market value of shares held by outsiders on the last trading
day of the second fiscal quarter. The SEC offers these figures free for about 2,400 mid-sized or larger
companies a year, including ones that later vanished. Dividing the change in value by the change in the number of shares looks
like a change in price.

**Why it fails.**

- **It is the price multiplied by the outsiders' share of the company.** Suppose the price stays at $10 and a large
  owner sells 20 of 100 shares to the public. The value held by outsiders rises from $600 to $800. The method
  shows a gain of 33 %, and the true gain is zero.
- **The error is tied to the ideas.** Purchases by managers and owners, spin-offs and changes of control all
  move the outsiders' share. A test would partly measure that.
- **Agreement with the market does not help.** Across all companies together, the method follows the US market in each
  of 15 years. Errors at single companies cancel in an average. They do not cancel in a chosen group.
- **Lost companies need real final prices.** I had assumed +20 % after a merger and −60 % otherwise. Those are
  guesses.
- **Dates and share classes do not match**, and dividends are missing.

**What was looked at.** I computed the method's yearly change for all companies together, to check the source. I also ran
the code with purchases shuffled at random. The planned ideas were never compared with a result, so the count stays at
138 ideas in 178 settings.

**What would work:** real closing prices for each class of share, with dividends and final payments, for all companies
of the time. The project had no free source for that. *Corrected the same day:* [FINDING-435](FINDING-435-fund-reports-price-most-us-companies.md)
shows that fund reports give the prices. Dividends and final payments are still missing.

**Lesson:** before building on a stand-in for a price, ask what else can move it, and whether the idea under test moves
the same thing.
