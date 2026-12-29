# Teladoc Health (TDOC): 2026-12-24

**View: avoid for now; the cash flow is smaller than it looks.** At $8.53 (2026-12-24) the base case loses about 5 % a year for three years, against an assumed gain of 8 % for the index.
If BetterHelp keeps shrinking, the loss is 26 % to 34 % a year.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

Teladoc has two businesses. Integrated Care sells video doctor visits and help with long illnesses, mostly to health insurers and employers. BetterHelp offers therapy online, mostly paid for by the patient.

| $M | 2023 | 2024 | 2025 | Year to September 2026 |
|---|---|---|---|---|
| Sales | 2,602.4 | 2,569.6 | 2,530.0 | 2,468.1 |
| Operating profit | −248.6 | −1,020.9 | −263.0 | −163.0 |
| Operating cash | 350.0 | 293.7 | 294.4 | 268.4 |
| Free cash flow, as the company counts it | 193.6 | 169.6 | 166.9 | 138.8 |

- **BetterHelp is shrinking.** Its sales fell 13 % last quarter and it kept only 2 % of them as profit before wear and tax. Patients who pay for themselves are leaving. Teladoc is moving to patients covered by insurance.
- **The other half is steady.** Integrated Care grew 2 % and kept 19 % of sales on the same measure. Five clients bring 31 % of its sales.
- **Free cash flow leaves out two costs.** Staff were paid $51M in shares over the last year. And about $27M of the cash was interest earned on savings that must soon go to lenders.
- **A large debt is due in June 2027.** It owed $1,000M at only 1.25 % a year. On 15 December it bought back $300M of that for $295M, and $700M remains. After that purchase it had about $555M in cash. It also has an unused $300M bank line, which would cost far more.
- **It can probably pay.** Cash, the bank line and a few months of cash flow are together larger than the debt. But little will be left to invest.
- **Lawsuits have no stated cost.** Patients are suing over how BetterHelp used their data before a 2023 agreement with the Federal Trade Commission.
- **The finance chief is new.** Michael Grasher started on 31 August.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Sales growth a year | −6 % | −1 % | +3 % |
| Final owner-earnings margin (about 3.0 % today) | 1.5 % | 5.0 % | 7.5 % |
| Exit multiple of owner earnings | 7 | 11 | 14 |
| Taken off the cash, $M | 120 | 60 | 50 |
| Value per share | $0 | $7 | $16 |
| **Return a year from $8.53** | **−69.4 %** | **−5.0 %** | **+23.8 %** |
| Highest price today that earns 10 % a year | $0 | $5 | $12 |

**The trend most likely to break the base case** is that BetterHelp keeps shrinking:

| | Return a year | Price that earns 10 % |
|---|---|---|
| BetterHelp keeps shrinking, exit multiple 8 | −33.9 % | $2 |
| BetterHelp keeps shrinking, exit multiple 11 | −25.7 % | $3 |
| Base business, exit multiple 8 | −14.0 % | $4 |

They are in `inputs-shrinking.json`, written before either file was run.

- **Owner earnings today are about $74M, my estimate.** That is the company's free cash flow of $139M, less $51M of share pay and $13M of interest earned beyond interest paid.
- **The base case is generous.** It asks for yearly owner earnings of about 1.6 times today's figure while sales shrink. In the past, 37 % of companies with a similar starting margin managed that ([FINDING-414](../../findings/FINDING-414-dossier-case-base-rates.md)). It still loses money.
- **BetterHelp keeps shrinking** means sales fall 4 % a year and the margin stays at 3 %. Total sales fell 3 % over the last year.
- **Interest rises.** I charge $12M a year, because new loans will cost much more than 1.25 %.
- **The share count includes 8 million more than today's 182 million,** for share pay already promised or likely.
- **Taken off the cash, base $60M:** the privacy lawsuits and more job cuts. `ledger.json` lists every item, including the December buy-back of notes (ADR-512).

## Compared with GoodRx

| | Teladoc | [GoodRx](../GDRX-2026-12-23/README.md) |
|---|---|---|
| Sales | Shrinking 3 % a year | Growing, helped by drug makers |
| Shrinking part | BetterHelp, down 13 % | Pharmacy codes, down 20 % |
| Debt above cash | About $145M | About $119M |
| Base return a year | −5.0 % | About +9 % |

Both have an old business that shrinks while a new one grows. Neither has shown yet that the new one will win.

## What would change the view

**It becomes attractive if** the price falls to about $4 to $5, or if BetterHelp's sales grow for two quarters in a row with a margin above 5 %.

**The view is wrong if** insured patients replace those who pay for themselves faster than expected. Teladoc aims for insured sales at a yearly rate above $125M by the end of 2026.

**Next review:** late February 2027, with full-year results and a plan for the $700M of notes.

## Sources

Reports to the SEC of February, August, October and December 2026, and [news of the February outlook](https://www.fiercehealthcare.com/health-tech/teladoc-health-offers-cautious-2026-outlook-it-shifts-telehealth-model).
