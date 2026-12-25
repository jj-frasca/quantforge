# Navient (NAVI): 2026-12-24

**View: cheap against its own accounts, but its loan losses keep surprising; watch it, and look closely near $4.80.** At $6.24 (2026-12-24) the base case returns about +10.3 % a year for three years, against an assumed 8 % for the index.
The shares cost about a quarter of the company's book value. If its old loans keep going bad, they could lose half their value each year.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

Navient owns about $41B of student loans. Most are old federal loans, which the government guarantees almost in full. The rest are private loans with no guarantee. Its Earnest brand makes new private student loans.

| $M | 2023 | 2024 | 2025 |
|---|---|---|---|
| Interest earned less interest paid | 862 | 536 | 519 |
| Added to reserves for bad loans | 123 | 113 | 280 |
| Net income | 228 | 131 | −80 |
| Shareholders' capital | 2,760 | 2,641 | 2,399 |

- **It split itself in two in the autumn.** One part holds the old loans and pays the old debt. The other is Earnest. A new parent, Navient Holdings, owns both.
- **Its own forecast is far above the share price.** It expects the old loans to leave $4.7B of cash by 2045, after debt is repaid. That is before office costs and tax. All the shares cost about $0.6B.
- **Bad loans keep surprising it.** In the third quarter it added $211M to reserves for loans it already held. It had added a large amount a year earlier too. A gain of $162M from selling old loans covered most of it.
- **Earnest is growing fast.** It lent $1.4B last quarter, 77 % more than a year before. Costs grew too, and so far this growth has not produced much profit.
- **Lenders are more nervous.** It owes $5.3B without security, all rated below investment grade. S&P put it on a negative outlook in October, and Moody's cut its rating to B1 on November 23.
- **It can buy back more shares.** On December 18 the board reportedly added $100M, for about $164M in all. That is over a quarter of the company's market value. The shares rose about 18 % the next trading day.

## Is the $4.7B believable?

I made a rough check, spreading the cash evenly to 2045 and taking off about $0.75B for offices and $0.6B for tax.

| | Worth today at 12 % a year |
|---|---|
| The company's forecast is right | about $1.3B |
| The loans bring in 10 % less | about $0.9B |
| The loans bring in 20 % less | about $0.5B |

**The market seems to expect the loans to bring in nearly 20 % less than Navient forecasts.** That is harsh, because the government stands behind most of them. But the unsecured debt has to be paid first, so shareholders wait longest and bear every shortfall.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Growth of income a year | −6 % | −2 % | +3 % |
| Profit after tax and interest (14 % of income today) | 6 % | 19 % | 28 % |
| Claims ahead of shareholders, $M | 50 | 100 | 150 |
| Price ÷ yearly profit at the end | 5 | 7 | 9 |
| Value per share | $2.10 | $8.40 | $17 |
| **Return a year from $6.24** | **−30.9 %** | **+10.3 %** | **+40.4 %** |
| Highest price today that earns 10 % a year | $1.50 | $6.30 | $13 |

For a lender, interest is a cost of doing business. So I use profit after interest, and leave debt out of the sums. The claims are the extra capital that new lending needs. Income means interest earned less interest paid, plus fees and sales of loans, about $500M a year.

**The trend most likely to break the base case** is that old private loans keep going bad. Income falls 6 % a year and profit drops to 3 % of it:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Old loans keep going bad, exit multiple 5 | −55.0 % | $0.40 |
| Old loans keep going bad, exit multiple 7 | −48.8 % | $0.60 |
| Base business, exit multiple 5 | +1.0 % | $4.80 |

They are in `inputs-shortfall.json`, written before either file was run.

- **I count about $70M of profit today.** It earned $56M in nine months. That includes one-time gains and losses that partly cancel out.
- **This method ignores what the loans could be sold for.** At the end of September, by its own estimate, their value less debts was close to the book figures. So the bad cases may be too harsh.
- **One point on the final multiple is worth about $1 a share,** 15 % of today's price.

## Compared with a similar company

Both own old federal student loans that shrink each year, and both are building something new.

| | Navient | [Nelnet](../NNI-2026-12-24/README.md) |
|---|---|---|
| Price ÷ my count of yearly profit | about 8 | about 16 |
| Price ÷ book value | about 0.24 | about 1.06 |
| Net income in nine months | $56M | $214M |
| Income that does not come from loans | small | more than half |
| Base case return a year | +10.3 % | +5.6 % |
| If the main risk happens, at the lower multiple | −55.0 % | −22.9 % |

**Nelnet is far safer, and priced for it.** Navient pays only if its forecasts stop being too hopeful.

## What would change the view

**It becomes attractive if** it adds nothing large to its reserves for two quarters in a row, or if it sells old private loans for at least their book value and uses the cash to buy shares.

**The base case is broken if** any of these happens:
- it adds more than $75M to reserves for existing loans in one quarter;
- S&P cuts its rating;
- it stops the dividend, now $0.16 a quarter.

**Next review:** late January to early February 2027, with the 2026 results.

## Limits

- `facts.json` comes from the old company, Navient Corporation, now Navient LLC. The new parent has filed only since October. The business is the same.
- `margins.json` gives no average, because the accounts of a lender do not show the figure it needs.
- I found the December 18 buyback and the Moody's cut in news reports. No 8-K for either was on file on December 25.

## Sources

The 10-K for 2025, the 10-Q to September 30, 2026, the results release and call of November 4, the presentation of October 21, and the 8-Ks of November 2, 2026. News reports for the ratings and the buyback.
