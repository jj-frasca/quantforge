# ANI Pharmaceuticals (ANIP): 2026-12-23

**View: watch closely; the base case is demanding.** At $79.25 (close of 2026-12-23) the base case returns about 10 % a year for three years, against an assumed 8 % for the index. It needs one drug to keep
growing and a new purchase to stop losing money. If that main drug stalls, the result is between −23 % and flat.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

ANI sells generic drugs and a few drugs for rare diseases. Its main product is Cortrophin Gel, a hormone injection for conditions such as gout and arthritis. Its principal rival is Acthar Gel.

| Year | 2023 | 2024 | 2025 | 12 months to September 2026 |
|---|---|---|---|---|
| Revenue, $M | 486.8 | 614.4 | 883.4 | 1,041.3 |
| Operating profit, $M | 47.0 | 0.6 | 111.1 | 166.5 |
| Owner earnings after interest, $M (operating cash − capital spending − stock pay) | 89 | 18 | 133 | 162 |

- **Cortrophin is nearly half of sales.** It brought in $138.7M last quarter, up 36 %.
- **Its forecast was changed on November 5.** ANI now expects $480M to $500M from Cortrophin this year. It said specialty pharmacies could not process new patients fast enough.
- **Generics are 36 % of sales and grew 11 %** last quarter, helped by new launches. Such gains often fade as rivals arrive.
- **It is buying Egetis of Sweden for about $540M.** Holders of 92 % of the shares accepted, and payment starts around December 29. After cash that comes with it, the price is about $414M.
- **Egetis is losing money.** It sells Emcitate, approved in the US on September 28 for a rare thyroid disorder. It lost SEK 147M last quarter (about $14M) on sales of SEK 21.5M. ANI sees peak sales above
  $300M and patent protection to 2045.
- **Debt will be about $917M.** That is $601M of bank loans and $316M of convertible notes. ANI puts net debt at 2.7 times yearly profit before depreciation.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | −4 % | +8 % | +13 % |
| Final owner-earnings margin (about 12.5 % with Egetis, 17 % without) | 9 % | 17 % | 20 % |
| Exit multiple of owner earnings | 8 | 11.6 | 13 |
| Value per share | $11 | $105 | $168 |
| **Return a year from $79.25** | **−48.7 %** | **+10.0 %** | **+28.6 %** |
| Highest price today that earns 10 % a year | $8 | $79 | $126 |

**The trend most likely to break the base case** is that insurers push back on Cortrophin's price, so it stops growing while Emcitate's launch keeps losing money. Revenue grows 1 % and the margin stays
at 12 %:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Cortrophin stalls, exit multiple 9 | −23.1 % | $27.10 |
| Cortrophin stalls, exit multiple 11.6 | −13.9 % | $37.94 |
| Base business, exit multiple 9 | +0.5 % | $60.43 |

They are in `inputs-cortrophin.json`, written before either file was run.

**Compared with history** ([FINDING-414](../../findings/FINDING-414-dossier-case-base-rates.md)): only 14 % of companies with similar margins did as well as this base case over three years, and 48 % did as
badly as the stress case. Part of the gap comes from how I start. I charge Egetis's losses against today's margin, and the base case assumes they end. Without Egetis, owner earnings before interest are about
$176M, and the base case needs about $223M, a rise of 27 %. That is still a lot to ask, and it is why the view is not more positive.

- **Starting margin** of 12.5 % is the last twelve months before interest (about $176M) less about $45M a year for Egetis. The $45M is my estimate from one quarter's loss.
- **Cash** of $294M is September's, less October buybacks and the purchase, plus the new loan and about $126M that comes with Egetis.
- **Claims** are $8M that ANI may owe on earlier purchases.
- **Base multiple** is what the shares cost before the purchase. With Egetis's losses counted, today's multiple is 19.
- **Shares** are 23.2M: those outstanding after October's buybacks plus an allowance for awards.

## What would change the view

**It earns a fresh valuation, and may be attractive, if** Cortrophin grows more than 25 % for two quarters while Egetis's losses shrink, or the price falls to about $60. At that price the base business earns
10 % a year at a multiple of 9.

**The base case is broken if** any of these happens:
- Cortrophin grows less than 10 % in two quarters running;
- a large insurer or Medicare restricts it or cuts its price;
- Egetis loses more than $60M in 2027;
- ANI buys another company before net debt falls below 2 times yearly profit before depreciation.

**Next review:** fourth-quarter results in late February 2027, which should give the first forecast that includes Egetis.

## Limits

- One point of margin changes the value by about $7.60 a share.
- The convertible notes turn into shares above about $74. ANI bought options that should cover most of that cost up to $114. Above $114 the notes dilute holders, so the bull value is somewhat too high.
- Interest of $26M a year after tax assumes about 6 % on the bank loans.
- ANI is appealing a court loss over royalties on CG Oncology's cancer drug. I count nothing for a win.
- Growth, margins and multiples are my judgement. The price is a Yahoo close.

## Second check

I checked taxes against the September report on 2026-12-24. No input changed.

- **Low tax payments lift the starting margin.** ANI paid $25M of income tax in the last 12 months against a charge of $41M. In 2026 the gap was mostly
  refunds received and tax owed but not yet paid.
- **With tax at the full charge,** the margins would be 1.5 points lower and the base case would return 5.6 % a year, not 10 % ([FINDING-417](../../findings/FINDING-417-low-cash-taxes.md)).
- **Only the $316M of convertible notes falls due inside the forecast, in September 2029** ([FINDING-419](../../findings/FINDING-419-debt-due-inside-the-forecast.md)). I first wrote that all $917M did, which was wrong: on December 11 the bank
  loans were extended to December 2031. Cash plus today's earnings up to that date would be about $574M. The notes turn into shares instead if the price stays above about $74.
- **A condition links the two.** If more than 20 % of the notes are still unpaid 91 days before they fall due, the bank loans fall due that day too, unless ANI holds enough cash to repay
  the notes plus $100M.

## Sources

SEC EDGAR, CIK 1023024 (`facts.json` holds annual figures with accession numbers):
- Results for the quarter to 2026-09-30: 0001023024-26-000077; 10-Q (debt, notes, court case): 0001023024-26-000078; 10-K for 2025: 0001023024-26-000014
- Egetis offer completed: 0001023024-26-000086; new loans: 0001104659-26-136989
- [Egetis report for the quarter to September 2026](https://www.inderes.dk/en/releases/interim-report-q3-2026-2)
