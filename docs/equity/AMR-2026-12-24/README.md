# Alpha Metallurgical Resources, Inc. (AMR): 2026-12-24

**View: a bet on higher coal prices, not a cheap share; wait for about $82 to $100.** At $151.32 (2026-12-24) the base case loses about 4.0 % a year for three years, against an assumed 8 % gain for the index.
If coal prices slump again, my method leaves nothing for the shares.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

Alpha is a large American miner of coal for steel, with mines in Virginia and West Virginia. It sells about a quarter of its coal at home at fixed yearly prices and exports the rest.

| $M | 2022 | 2023 | 2024 | 2025 | 12 months to September 2026 |
|---|---|---|---|---|---|
| Revenue | 4,102 | 3,471 | 2,957 | 2,129 | 2,101 |
| Operating profit | 1,581 | 863 | 228 | −61 | −50 |
| Net income | 1,449 | 722 | 188 | −62 | −50 |
| Cash from operations | 1,484 | 851 | 580 | 145 | 135 |
| Capital spending | 164 | 245 | 199 | 127 | 149 |

- **It loses money although steel coal is dear.** It lost $9M last quarter. It received $121 a ton, and the coal cost $107 a ton before overheads.
- **American prices lag far behind Australian ones.** Most of its exports are sold on American prices: $107 a ton last quarter, against $150 for tons sold on Australian prices.
- **Next year looks much the same.** It has sold 3.5M tons at home for $135 a ton, about the same price as this year. It expects costs of $104 to $110 a ton.
- **Its port is damaged.** A storm wrecked a main loading machine at the terminal it partly owns. A new one takes about two years. It expects insurance to pay.
- **It has almost no debt** and $334M of cash.
- **It has bought back a great deal:** 7.1M shares for $1.2B since the programme began, at an average of $166. About 12.7M are left.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Growth of revenue a year | −1 % | +4.5 % | +9 % |
| Owner earnings margin (about −2.5 % today) | 2 % | 6.5 % | 14 % |
| Price ÷ owner earnings at the end | 10 | 10 | 10 |
| Value per share | $28 | $134 | $340 |
| **Return a year from $151.32** | **−43.2 %** | **−4.0 %** | **+31.0 %** |
| Highest price today that earns 10 % a year | $21 | $100 | $256 |

**The trend most likely to break the base case** is another coal price slump. Sales fall 5 % a year and the company only breaks even:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Coal price slump, exit multiple 8 | −100 % | $0 |
| Coal price slump, exit multiple 10 | −100 % | $0 |
| Base business, exit multiple 8 | −10.2 % | $82 |

They are in `inputs-slump.json`, written before either file was run.

- **The −100 % is a limit of the method, not a forecast of bankruptcy.** With no earnings, its cash is smaller than what it owes for old mines and miners. A company with coal, cash and almost no debt would still sell for something, because prices can recover.
- **Today's −2.5 %** is about $114M of profit before interest, tax and write-downs, less about $137M to keep its mines going and about $28M for the port.
- **The base case needs about $17 a ton more** than today, with costs unchanged. That lies between this year and 2024.
- **I take off $400M** for cleaning up mines, pensions, injured workers and miners' lung disease. Its balance sheet shows about $505M before tax.

## Compared with Warrior and Alliance

| | Alpha | [Warrior](../HCC-2026-12-24/README.md) | [Alliance](../ARLP-2026-12-24/README.md) |
|---|---|---|---|
| Profit from $10 more a ton, before tax | about $12 a share, 8 % of the price | about $3 a share, 3 % of the price | not comparable |
| Owner earnings margin | about −2.5 % | 18 % | 20.7 % |
| Base return a year | −4.0 % | −3.1 % | +7.0 % |

**Alpha gains most if coal prices jump, and Warrior survives best if they do not.** Someone who expects a jump would choose Alpha. I have no basis for expecting one.

## What would change the view

**It becomes attractive if** the price is near $82, where even a multiple of 8 earns 10 %. It also does if it receives $135 a ton or more for two quarters with costs below $107, and the price is still below $150.

**The base case is broken if** any of these happens:
- it still uses more cash than it makes in the middle of 2027;
- costs rise above $110 a ton;
- the insurer refuses to pay for the port machine.

**Next review:** February 2027, with full-year results.

## Limits

- Small changes in price or cost move the value a great deal, so the values here are rough.
- A tax credit for steel coal ends after 2029, just after my last year. Without it, costs would be higher.
- `margins.json` starts in 2017 and includes companies it later merged with or sold.
