# Quanex Building Products (NX): 2026-12-28

**View: a fair price for a fragile company; wait for lower debt or about $11.** At $15.56 (2026-12-28) the base case returns about 9.3 % a year for three years, against an
assumed 8 % for the index. But if sales shrink 2 % a year and the margin slips from 6 % to 5 %, it loses 8 % to 19 % a year.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

The company makes parts for windows, doors and cabinets. About two thirds of its sales are in the United States and a quarter in Europe. It nearly doubled in size in 2024 by
buying Tyman, a British maker of window and door hardware.

| $M, years to October | 2024 | 2025 | 2026 |
|---|---|---|---|
| Sales | 1,278 | 1,838 | 1,886 |
| Adjusted profit before interest, tax and depreciation | | 243 | 216 |
| Net profit | 33 | −251 | 49 |
| Operating cash | 89 | 165 | 135 |
| Equipment | 37 | 63 | 50 |

- **It held up better than its market.** US window shipments fell about 5 % in the year to September. Quanex's volumes fell about 0.6 %, my sum from its report. That is not
  like for like, because it also sells in Europe and to cabinet makers.
- **More decline is expected.** The research firm Ducker expects US window shipments to fall another 3.4 % in 2027. The company says its 2027 sales could be flat, with
  pressure on margins.
- **Costs are rising faster than prices.** Adjusted profit fell from 13.2 % to 11.5 % of sales.
- **Debt is the main risk.** It owes $652M against $92M of cash, at about 6.5 % interest. It repaid $49M in the year. **About $548M falls due in the year to October 2029,** so it must borrow again.
- **It probably overpaid for Tyman.** It wrote off $302M in 2025.
- **One customer buys 12 % of its sales.**

## Warning signs

- **Shareholders are suing** over what it said about Tyman and about problems at its Mexican window and door business. It has asked the court to dismiss the case and has set no money aside.
- **Its accounting checks were weak.** The controls over its cash flow statement failed in 2024 and 2025. It says they were fixed in 2026. It also changed auditors in January 2026.
- **The chief executive sold shares** worth about $337,000 at about $19.71 in late November, two weeks before the results. The price is now 21 % lower. Insiders reported no
  purchases on the market since February.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Sales growth a year | −3 % | +1 % | +4 % |
| Final owner-earnings margin (about 6 % now) | 4 % | 6 % | 8 % |
| Exit multiple of owner earnings | 9 | 11 | 12 |
| Taken off the cash, $M | 90 | 30 | 20 |
| Value per share | $3 | $20 | $39 |
| **Return a year from $15.56** | **−45.4 %** | **+9.3 %** | **+36.0 %** |
| Highest price today that earns 10 % a year | $2 | $15 | $29 |

**The trend most likely to break the base case** is that window sales keep shrinking:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Sales −2 % a year, margin 5 %, exit multiple 9 | −19.3 % | $6 |
| Sales −2 % a year, margin 5 %, exit multiple 11 | −8.2 % | $9 |
| Base business, exit multiple 9 | −0.6 % | $11 |

They are in `inputs-shrink.json`.

- **Owner earnings were about 6 % of sales in 2026:** $135M of operating cash, less $50M of equipment and $5M of share pay, plus about $36M of interest after tax. The five-year average is 6.3 %.
- **The cases are far apart because of the debt.** The debt is almost as large as the value of all the shares, so small changes in the business move the shares a lot.
- **The base case assumes it can renew its loans** at about today's interest rate.
- **Taken off the cash, base $30M:** my allowance for the lawsuit, old claims over a window sealant, and closing plants. It is a guess.

## What would change the view

**It becomes attractive if** the price falls to about $11, or if debt falls below $550M while the margin holds at 6 %.

**The base case is broken if** any of these happens:
- owner earnings fall below 5 % of sales over a full year;
- its volumes fall as fast as the market;
- it renews its loans at more than 8 % interest.

**Next review:** March 2027, with first-quarter results and the first forecast for 2027.

## Sources

Annual report for the year to October 2026, results of 10 December 2026, and insider filings.
[December results call](https://www.webull.com/news/16084204508890112) for the Ducker figures and the 2027 comments.

## Can the business repay its banks by August 2029?

**Even the bull case leaves about $152M to fund** if Quanex relies on the
cash and earnings in this model. The $322M of unused revolving credit
cannot close that gap on its own. Both the revolver and the term loan
mature on August 1, 2029. The $175M interest rate swap ends then too.

[The 2026 annual report, Liquidity and Note 9](https://www.sec.gov/Archives/edgar/data/1423221/000142322126000118/nx-20261031.htm)
shows $443.750M on the term loan and $148.500M on the revolver at October
31. The $592.250M principal falls due in installments of $25M in each of
fiscal 2027 and 2028 and $542.250M in fiscal 2029. The larger $547.504M
figure for 2029 includes $5.254M of finance leases and other payments.

Use the original $92M opening cash plus [each year's owner earnings](result.json)
less $34M of annual after-tax interest. Assume no payouts, claims, cash
reserve or further borrowing. Compare with all bank principal, so earlier
installments count once. All figures below are in millions of dollars.

| Case | Funds after two years | Funds after three years | Bank principal still unfunded after three years |
|---|---:|---:|---:|
| Bear | 204.381 | 239.233 | 353.017 |
| Base | 253.726 | 336.315 | 255.935 |
| Bull | 304.355 | 440.075 | 152.175 |

The three-year column credits earnings beyond the deadline. Neither
column estimates cash on the maturity date. Owner earnings charge share
pay, actual working capital varies, and interest could fall as debt is
repaid. The comparison also leaves out lease payments. It measures reliance
on refinancing or other funding under the model. It gives no probability
of default.

**Debt reconciliation.** Including $52.080M of finance leases and other
debt gives $644.330M before unamortized fees and $636.234M after fees.
Note 9 does not reconcile to the original $652M assumption above. Keep
that distinction when checking the next debt schedule. Principal is already
deducted in the valuation, so the funding gap is no additional claim.

At the original $15.56 price and 10 basis points each way, the unchanged
base case returns 9.23% a year, above the assumed net index return of 8%
and below the 10% hurdle. The price for 10% is $15.24. At the March review,
check the amount committed **beyond** August 1, 2029 and its rate before
relying on the renewal assumption. The ADR-573 forecast stays frozen.

Reproduce the cost calculation from `backend/` with
`PYTHONPATH=. uv run python scripts/company_dossier.py net ../docs/equity/NX-2026-12-28/inputs.json 10 10`.
