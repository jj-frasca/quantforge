# FINDING-632 — Matching bond face amounts would leave rate exposure unchecked

**30 December 2026.** Neither standard contract could be sized from the
permitted sources. The two month-end studies still lack an execution test.
Their code gives a more useful quantity to check first, the change in
position value for a one basis point move in yield.

## What the studies held

In [the shared calculation](../../backend/app/research/lab/month_end_abroad.py),
`_earned` takes the change in a zero-coupon bond's **price relative to its
opening price** and deducts borrowing. Then `together` averages returns
across available countries. So equal weights refer to equal initial market
values. Equal payments at maturity can have different initial values.

For a continuously compounded decimal yield y, the opening price per
dollar due in ten years is exp(−10y). The magnitude of its derivative
divided by price is 10. For an immediate one basis point increase in
yield, the first-order loss on a position worth V is 10 × 0.0001 × V,
holding exchange rates and funding fixed.

| Full basket on $100,000 | Example | Opening value per country | Approximate loss per bp |
|---|---|---:|---:|
| [Four countries](FINDING-537-month-end-notes-held-up-abroad.md) | Canada | $25,000 | $25.00 |
| [Three countries](FINDING-540-month-end-rule-held-up-twice.md) | Australia | $33,333.33 | $33.33 |

These are model sensitivities at entry. The remaining term shortens by
exit. The illustration assumes all countries are present. For example,
[the second study](../../backend/app/research/lab/month_end_new_countries.py)
ends Swiss coverage in July 2025, so the three-way split does not describe
its last months.

## Where the proposed check stopped

Select the largest reported contributor from each basket after seeing
results. Compare one standard Canadian CGB or Australian XT contract's
USD face U with $100,000 divided by the full country count n. The capital
at which one lot first fits that face budget would be n × U. This tests
only a proposed sizing shortcut. Neither a pass nor a failure establishes
whether whole lots match the dollar sensitivity above.

The [Montréal Exchange terms](https://www.m-x.ca/en/terms-of-use) limit
the access grant to private personal use. ASX website Terms of Use,
under permitted use and prohibited conduct, restrict automated access
and republication. The review could not establish the required permissions.
No contract facts were captured. The planned 18 December currency
observations from the Federal Reserve's 21 December H.10 release were
unnecessary without those inputs and were left unread.

Retire this route unscored. A test of implementation would need permitted
contract sensitivities in a common currency, integer lots, financing and
actual tradable prices. Independent review confirmed the calculation and
source stop. No return, yield history or alternative instrument was
examined. No new strategy trial, cost change or revision to either finding.
