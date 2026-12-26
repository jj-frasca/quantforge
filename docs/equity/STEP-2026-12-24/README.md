# StepStone Group (STEP): 2026-12-24

**View: wait; fees are growing fast, but it owes its wealth team about $2.9B.** At $41.32 (close of 2026-12-23) the base case returns about 10.3 % a year for three years, against an assumed 8 % for the
index. If withdrawals from its open-ended funds match new money, the loss is 3 % to 12 % a year.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

StepStone chooses private-market investments for pension funds and wealthy people. Fiscal years end in March.

| Quarter to September | 2025 | 2026 |
|---|---|---|
| Fee revenue, $M | 217 | 298 |
| Profit from fees, $M | 79 | 126 |
| Money that earns fees, $B | 133 | 158 |
| Net result under accounting rules, $M | −575 | +65 |

- **The debt to its wealth team is the main fact.** In 2022 the managers of its private-wealth unit received a share of that unit's profit. They can now demand that StepStone buy it, and StepStone can force the sale from June 2027.
- **That debt was $2,897M in September,** against $2,266M in March. The company's market value is about $5.2B. The price is the unit's profit times 14.2, a multiple based on StepStone's own share price, so
  it rises with success.
- **It can pay up to 75 % in new units** that become shares. At today's price that would add about 53 % to the share count. The rest, about $0.7B to $0.9B, needs cash or loans. It had $297M of cash.
- **It has dropped this year's extra dividend** to save cash for this, and says it may borrow or sell shares.
- **This also explains its reported losses.** Each rise in the debt is booked as staff cost.
- **Fees are growing quickly.** Management fees rose 36 % and the margin on fees rose to 42 % from 36 %.
- **No client pays more than 5 % of fees.**
- **A joint operating chief stepped down in November** and stays as an investor.

## Three cases to late 2029

All cases assume that the wealth team is paid in 2027 with about $1B of cash, including interest, and 67M new units.

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | −3 % | +12 % | +20 % |
| Final owner-earnings margin before interest (35 % today) | 26 % | 34 % | 36 % |
| Exit multiple of owner earnings | 8 | 14 | 17 |
| Claims, $M | 800 | 1,000 | 1,300 |
| Value per share | $17 | $55 | $85 |
| **Return a year from $41.32** | **−25.4 %** | **+10.3 %** | **+27.2 %** |
| Highest price today that earns 10 % a year | $13 | $42 | $64 |

**The trend most likely to break the base case** is that wealthy clients take out as much as they put in, after the team has been paid for past growth. Revenue then grows 3 % a year and the margin slips to 30 %:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Withdrawals match new money, exit multiple 10 | −12.4 % | $21 |
| Withdrawals match new money, exit multiple 14 | −3.1 % | $28 |
| Base business, exit multiple 10 | −0.1 % | $31 |

They are in `inputs-withdrawals.json`, written before either file was run.

- **Starting revenue** of $1,450M is last quarter's adjusted revenue for a year: fees plus profits from investments already sold.
- **Starting margin** of 35 % is about $510M: last quarter's adjusted profit for a year, before the share of partners in its units, after 22.6 % tax and before interest.
- **Claims** of $1,000M are a quarter of about $3.7B, the size I expect the debt to reach by mid-2027, plus interest. In the other cases it is smaller or larger.
- **Shares** are 194M: 126.5M shares, units and awards today, plus 67M new units, which are the other three quarters at today's price.
- **Investments** in its own funds count at 75 % of their $286M value. Unpaid shares of fund profits are left out.
- **Few similar companies did as well as the base case.** It needs yearly owner earnings to reach 1.4 times today's figure in three years. In the past, 31 % of companies with a similar starting margin managed that ([FINDING-414](../../findings/FINDING-414-dossier-case-base-rates.md)).

## What would change the view

**It earns a fresh valuation, and may be attractive, if** the wealth team is paid mostly in cash without a share sale, or agrees to a fixed price. A price near $31 would also do it.

**The base case is broken if** any of these happens:
- the team demands payment while the share price is much lower than today;
- money that earns fees grows less than 8 % over a year;
- a large open-ended fund limits withdrawals.

**Next review:** early February 2027, with third-quarter results.

## Second check

I checked StepStone's open-ended US funds on 2026-12-24 against their own SEC reports. No input changed.

| Quarter to September, $M | New money 2025 | New money 2026 | Withdrawals 2025 | Withdrawals 2026 |
|---|---|---|---|---|
| Private Markets, $6.3B | 525 | 205 | 335 | 154 |
| Venture & Growth, $9.5B | 717 | 798 | 28 | 71 |

- **The older fund has almost stopped growing.** New money was 1.3 times withdrawals, and its investments lost about 0.5 %.
- **The venture fund carries the growth, and it slowed too.** New money halved from $1,516M in the June quarter.
- **That fund leans on one company.** SpaceX is about 5 % of it directly and 11 % through other funds.
- **It pays StepStone a share of its gains once a year, in December.** $319M was owed in September. My starting revenue leaves this out, because it uses the September quarter. The December quarter will look
  strong for this reason, but the fee ends if the gains do. The fund gained 11.6 % in the June quarter and 4.1 % in the next.
- **StepStone's own share price at the payment matters more than I showed.** If the wealth team is owed the same $3.7B and the new units are priced at $30, there are 219M shares and the base case returns 5.9 % a year. At $50 it
  returns 12.7 %. In practice the debt would move with the share price too, which softens this. Dot found it.
- **These funds can limit withdrawals.** Private Markets offers to buy back up to 5 % of its shares a quarter, and Venture & Growth up to 2.5 %. So the table shows what was paid out, not all that investors may have wanted.
- **Corrected 2026-12-24:** the first version of this section said that the venture fund gained 14 % and then 0.6 %. I had worked that out from its size and flows. The figures above are the returns the fund reports.
- **The debt to the wealth team depends on these funds,** so slower growth lowers both the profit and the debt.

Every quarter is in [`flows.json`](../../evidence/open-ended-fund-flows/flows.json).

## Limits

- **The size and form of the payment decide the result.** The company says the final amount may differ materially from its estimate.
- I count all profit of partly owned units as StepStone's. Partners in units other than private wealth may keep some of it, which would lower every case.
- `company_dossier.py check` did not find this debt, because it is filed under staff pay.
- There is no useful margin history, for the same reason.
- Growth, margins and multiples are my judgement. The price is a Yahoo close.

## Sources

SEC EDGAR, CIK 1796022 (`facts.json` holds annual figures with accession numbers):
- Results for the quarter to 2026-09-30: 0001628280-26-071031; 10-Q (wealth-team agreement, funding): 0001628280-26-072165
- 10-K for FY2026 (clients): 0001628280-26-038446; operating chief: 0001796022-26-000008
- Venture & Growth fund, half-year to September 2026: 0001213900-26-126849; Private Markets: 0001213900-26-126854
