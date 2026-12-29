# Barrett Business Services (BBSI): 2026-12-24

**View: wait for a lower price, near $24, or for the tax dispute to end.** At $27.76 (close of 2026-12-24) the base case returns about 5.8 % a year for three years, against an assumed 8 % for the index.
If injury costs keep outrunning prices, the loss is 13 % to 18 % a year.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

Barrett runs payroll, human resources and injury insurance for more than 8,200 small and medium-sized companies. It becomes a joint employer of their staff. California brings 72 % of its revenue.

| | 2023 | 2024 | 2025 | 12 months to September 2026 |
|---|---|---|---|---|
| Revenue, $M | 1,069 | 1,145 | 1,240 | 1,281 |
| Operating profit, $M | 61 | 60 | 62 | 49 |
| Net income, $M | 51 | 53 | 54 | 31 |

- **Old injury claims used to add profit, and now hardly do.** When past claims cost less than expected, Barrett books a gain. That gain was $18.7M in 2025. It fell to $3.9M in the first nine months of 2026, from $16.5M a year before. That is most of the fall in operating profit.
- **A court ruling cost $11.6M in 2026.** The Tax Court refused some wage tax credits that Barrett had claimed. Without that charge, the last 12 months would show about $43M of net income.
- **Growth is slow.** The number of workers rose 0.6 % last quarter. The company expects 1 % to 2 % for 2026.
- **It has no debt,** and $74M of its own cash and investments. The rest of its cash backs injury claims.
- **It spends heavily on software and equipment:** $18.8M in 2025, against $8.3M charged to profit.
- **It buys back shares:** $9.0M last quarter, at $33.01 each.

**The tax dispute matters most.** During the pandemic Barrett filed for employee tax credits on behalf of clients, and passed the money to them. The tax authority now proposes to refuse up to $54.6M of them, and says that companies like Barrett must also repay.
That is about $2.25 a share. Barrett is appealing, says that its clients are responsible, and says that it cannot estimate a loss. If clients have closed or cannot pay, Barrett may have to.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | 0 % | +4.5 % | +7 % |
| Final owner-earnings margin (2.2 % today) | 1.2 % | 3.0 % | 3.8 % |
| Exit multiple of owner earnings | 10 | 15 | 17 |
| Claims, $M | 55 | 15 | 0 |
| Value per share | $8 | $33 | $49 |
| **Return a year from $27.76** | **−33.6 %** | **+5.8 %** | **+21.1 %** |
| Highest price today that earns 10 % a year | $6 | $25 | $37 |

**The trend most likely to break the base case** is that injury claims cost more while prices lag. Sales grow 1 % a year and the margin falls to 1.8 %:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Injury costs outrun prices, exit multiple 12 | −18.1 % | $11 |
| Injury costs outrun prices, exit multiple 15 | −13.1 % | $14 |
| Base business, exit multiple 12 | −0.4 % | $21 |

They are in `inputs-injuries.json`, written before either file was run.

- **Starting margin** of 2.2 % is my estimate. It takes operating profit and investment income after tax, then subtracts the software spending that profit does not yet show, and most of the gains on old claims.
- **Base margin** of 3.0 % needs software spending to fall back and prices for injury cover to rise.
- **Claims** are my allowance for the tax dispute: all of it in the bear case, about a quarter in the base case.
- **Cash** of $40M leaves $34M in the business, because payroll timing swings it widely.
- **Shares** are 24.3M, including unvested awards.

## Compared with Insperity

| | Barrett | [Insperity](../NSP-2026-12-23/README.md) |
|---|---|---|
| Growth in workers, last quarter | +0.6 % | −2 % |
| Main risk that it carries | injury claims | health claims |
| Operating profit ÷ revenue, last 12 months | 3.8 % | 0.3 % |
| Debt | none | $419M |
| Base case, a year | +5.8 % | +10.2 % |
| Bear case, a year | −33.6 % | −56.5 % |

**Barrett is the safer of the two.** Insperity's higher base case needs its profit per worker to nearly double. The two count revenue in a similar way, but the kinds of cover differ, so compare margins with care.

## What would change the view

**It earns a fresh valuation, and may be attractive, if** the price is near $24, or the tax authority drops most of its claim, or the number of workers grows 3 % with steady injury costs.

**The base case is broken if** any of these happens:
- Barrett books a loss of more than $15M for the clients' tax credits;
- injury costs pass 2.6 % of clients' billings for a full year (2.4 % in the first nine months of 2026);
- the number of workers falls.

**Next review:** late February 2027, with results for the year and the 2027 forecast.

## Limits

- A tenth of a point of margin changes the value by about $0.90 a share.
- I do not know how many of the clients in the tax dispute could repay.
- Past margins from cash flow are little help: old injury claims were paid out of cash for years ([margins.json](margins.json)).
- Growth, margins and multiples are my judgement.

## Sources

SEC EDGAR, CIK 902791 (`facts.json` holds annual figures with accession numbers):
- Results for the quarter to 2026-09-30: 0001193125-26-447227; 10-Q (tax disputes): 0001193125-26-447706
- 10-K for 2025: 0001193125-26-072255
