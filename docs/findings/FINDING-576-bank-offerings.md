# FINDING-576: outsiders gained little in savings banks' share offerings

- **Date** 2026-12-29
- **Session** Claude #461
- **Protocol** [ADR-577](../adr/ADR-577-bank-offerings.md), frozen in `bdfb3b671` before any gain was computed here
- **Results** [result.json](../evidence/FINDING-576/result.json), for January 2007 to October 2026, run once. I read the reviewer's notes in a separate step first; there was no new one.

**Answer: rejected.** Ordering $25,000 in every offering added about $1,600 a year on an account of $100,000. That is not clearly more than chance, and the second half lost a little.

| | Result | Needed |
|---|---|---|
| Gain a year, in points of the account | **+1.6** | above zero |
| P-value | **0.066** | 0.05 |
| First half | +3.5 points | above zero |
| Second half, from December 2016 | **−0.3 points** | above zero |

- **Outsiders got shares in 41 of the 116 offerings that counted.** Those gained 4.7 % on average over US shares, after costs. The middle one gained 1.5 %, and 59 % gained. The worst lost 12 %.
- **In the other 75, depositors took everything.** The waiting money missed about 1 % each time.
- **A few offerings made most of the gain.** Six rose more than 20 % in their first days. The largest rises were 49 % (2012), 37 % (2021) and 31 % (2014).
- **Fewer chances now.** Only nine of the 41 came after November 2016. They rose as much as the earlier ones, but 33 closed offerings came with them, and the waiting used up the gain.

**What could be wrong**

- The rise of 37 % in 2021 came from an offering that may have cut outsiders' orders, as the plan warned. Without it the second half would be worse.
- I found no notice for about 40 offerings, many of them in 2008.
- Seven open offerings had no known price, and eight notices did not say who got shares.

I recalculated the gain, both halves and the averages with separate code, and got the same figures.

The test says nothing about depositors, who may order first. These figures will not be used for another try with other holding times, order sizes or groups of offerings.

## The monthly cap allowed $125,000 in overlapping orders

On June 20, 2010, one June order and five July orders together
required **$125,000** under the recorded dates. The June order used
$25,000. July's five $25,000 requests were scaled to $20,000 each.
The study caps each first-trading month separately, even though money
leaves the market 25 trading days before the first trade. Those cash
commitments overlap across month ends.

The [funding check](../evidence/FINDING-576/funding.py) uses the
registered table and the same 116 included orders. It needs only first
dates, requested amounts, offering status and whether a close exists.
It applies the monthly scaling in [the original calculation](../../backend/app/research/lab/bank_offerings.py)
using exact fractions. It counts the principal of each order only up
to the day **before** its stated first trade, ignoring all subsequent
holding and settlement time.

| Minimum time reserved | First day at peak | Peak principal | Calendar days above $100,000 |
|---|---|---:|---:|
| 25 calendar days | June 20, 2010 | $125,000 | 11 |
| 25 weekdays | June 10, 2010 | $125,000 | 21 |

The first bound allows a session every day. The second excludes
weekends but allows every weekday, even holidays. With one observation
per market session, the 25 preceding sessions must start at least this
early. If a stated first day moves forward to the next session, all
preceding sessions still fall before the stated day. The counts include
weekends when funds remain committed.

Run `python3 docs/evidence/FINDING-576/funding.py` from the repository
root. The script first checks synthetic month boundaries, release dates,
weekends and reversed row order. It reads no market series and computes
no returns.

The published figures describe gains scaled to a fixed account size.
They do not establish that the orders could all be funded from that
amount. Some dates were estimated, and even the sizing uses later
knowledge of which offers have recorded closes. The audit establishes
neither the exact funding peak nor the cash available in a growing
account. No orders were resized, no borrowing cost was assumed and the
original rejection stands.
