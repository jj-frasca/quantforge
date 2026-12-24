# LegalZoom (LZ): 2026-12-23

**View: wait for the number of subscriptions to stop falling.** At $4.00 (close of 2026-12-21) the base case returns about 19.7 % a year for
three years, against an assumed 8 % for the index. That depends on a rising margin. Subscriptions fell 5 % in a year, and higher
prices hid it. If they keep falling, the return is about −15 % a year. The shares have lost 60 % in a year.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

LegalZoom helps small businesses form companies and stay in line with the rules, mostly by subscription. It has no debt.

| | 2023 | 2024 | 2025 | Year to September 2026 |
|---|---|---|---|---|
| Revenue, $M | 661 | 682 | 756 | 797 |
| Owner earnings, $M (operating cash − interest income − capital spending − stock pay) | 17 | 21 | 27 | 41 |
| Owner earnings, % of revenue | 2.6 | 3.0 | 3.5 | 5.2 |

- **Stock pay takes most of the cash.** The company reports free cash flow of $109M for nine months, before $64M of pay in stock. It
  spent $103M on buybacks. Stock pay is falling, down 28 % from a year earlier.
- **Fewer subscriptions bring in more.** They fell 5 % in a year to 1.85M. Average revenue from each over twelve months rose 9 %.
  Third-quarter subscription revenue grew 11 %. One customer can hold several subscriptions, and the company does not give a count of
  customers.
- **New business is shrinking.** The company formed 13 % fewer businesses in the third quarter, and one-time revenue fell 14 %.
- **Finding customers costs more.** It spent $159M on this in nine months, up 17 %. It says AI summaries in Google search
  reduce its free traffic.
- **Growth has nearly stopped.** The fourth-quarter forecast is 1 %. The company also cut its profit forecast for the year in
  November, and the shares fell 24 % in two days.
- **It just bought a business.** On 14 December it paid $52.5M in cash for Nav, a credit-information service, and promised
  Nav's staff $15M of stock. The company says Nav will not matter to 2026 results.
- **One part is growing well.** Subscriptions with human experts, such as legal advice, grew 17 % and bring in 49 % of revenue.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | −8 % | +3 % | +7 % |
| Final owner-earnings margin (5.2 % today) | 1 % | 7.5 % | 11 % |
| Exit multiple of owner earnings | 8 | 13.7 | 14 |
| Value per share in 2029 | $1.30 | $6.90 | $10.80 |
| **Return a year from $4.00** | **−31.0 %** | **+19.7 %** | **+39.3 %** |
| Highest price today that earns 10 % a year | $1.00 | $5.10 | $8.10 |

**The trend most likely to break the base case** is that subscribers keep leaving and price rises stop working. Revenue then falls 3 %
a year and the margin drops to 3.5 %:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Subscribers keep leaving, exit multiple 8 | −15.3 % | $1.80 |
| Subscribers keep leaving, exit multiple 13.7 | −6.5 % | $2.50 |
| Base growth, margin stays at 5.2 % | +8.1 % | $3.80 |
| Base business, exit multiple 8 | +5.7 % | $3.50 |

They are in `inputs-subscribers.json`, written before either file was run.

- **Starting margin** is the last twelve months' cash.
- **The margin gain** in the base case is an assumption, not a fact. It rests on lower stock pay and a smaller technology staff.
  Without it the return is about the same as the index.
- **Cash** is $129M: the September balance less the price of Nav.
- **Base multiple** is the company's own today, after cash.
- **Shares** are 175M: October's count plus my allowance for unvested stock. Up to 27M more could be issued if all goals are met.

## What would change the view

**It earns a fresh valuation, and may be attractive, if** the February report shows subscriptions steady from one quarter to the next,
business formations falling less than 5 %, and stock pay below $80M a year. A price near $2.50 would also do it, since the
weaker business then earns 10 % if the multiple holds.

**The base case is broken if** any of these happens:
- subscriptions fall more than 5 % again over the next year;
- subscription revenue growth drops below 5 %;
- the company makes another purchase before subscription numbers recover;
- stock pay rises again.

**Next review:** late February 2027, with full-year results.

## Limits

- Owner earnings are small next to revenue, so one point of margin changes the 2029 value by about $0.70 a share.
- The company collects subscription money in advance. If sales shrink, that help to cash reverses.
- I give no value to Nav beyond removing its price from cash, so the cases may be slightly low.
- Growth, margins and multiples are my judgement. The price is a Yahoo close.

## Second check

I checked taxes against the September report on 2026-12-24. No input changed.

- **Part of the starting margin is tax put off.** Deferred tax was about $12M in the last 12 months, which is 1.5 points of margin.
- **With tax at the full charge,** the base case would return 11.9 % a year, not 19.7 %. Without the assumed margin gain it would return about −2 %,
  not 8 % ([FINDING-417](../../findings/FINDING-417-low-cash-taxes.md)).

## Sources

SEC EDGAR, CIK 1286139 (`facts.json` holds annual figures with accession numbers):
- Results for the quarter to 2026-09-30: 0001286139-26-000035; 10-Q: 0001286139-26-000036
- Nav purchase, 2026-12-15: 0001286139-26-000039
