# Collegium Pharmaceutical (COLL): 2026-12-23

**View: avoid before 23 January.** From that date Teva may sell a generic version of Belbuca, about a quarter of sales, if US
regulators approve it. At $25.99 (close of 2026-12-21) the base case, with no such launch, still loses about 8 % a year for three
years. If Teva launches, almost nothing is left for shareholders after the debt. The shares have lost about 48 % in a year.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

Collegium sells opioid painkillers and two drugs for attention deficit disorder, Jornay and Azstarys. It buys drugs that others
developed.

| | 2023 | 2024 | 2025 | Year to September 2026 |
|---|---|---|---|---|
| Revenue, $M | 567 | 631 | 781 | 815 |
| Owner earnings before interest, $M (operating cash + after-tax interest paid − interest income − capital spending − stock pay, without purchase costs) | 291 | 226 | 333 | 362 |
| Owner earnings, % of revenue | 51 | 36 | 43 | 44 |

- **A screen sees no debt here.** The company files its loans under tags that my screen missed, so it showed a multiple of 2.2. With
  $1.2 billion of debt and similar claims, the multiple is 5.4.
- **The Belbuca date is easy to miss.** I did not find it in the company's latest annual or quarterly report. It is in a 2022 filing
  by the drug's earlier owner. Management said in November that it had seen no sign of a Teva launch.
- **Generics have already hit another drug.** Nucynta sales fell 44 % in the third quarter after generics arrived in 2026. The company cut
  its 2026 revenue forecast by $40M in August, mostly for that reason.
- **Growth is bought.** The company paid $655M for Azstarys in May and may owe up to $135M more. Jornay came with a purchase in 2024.
  Neither price passes through operating cash.
- **Jornay is growing well.** Its sales rose 24 % in the third quarter, to $52M.
- **Patents end:** Belbuca and Jornay in 2032, and most Azstarys patents in December 2037. Xtampza's run to 2030 and 2036.
- **New convertible notes:** in December it sold $230M of notes that convert at $32.25, and used most of the money to retire older ones.
  About $624M of its main loans falls due in 2030.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | −13 % | −3 % | +3 % |
| Final owner-earnings margin (43 % at the start) | 27 % | 38 % | 43 % |
| Exit multiple of owner earnings | 2.5 | 3.5 | 4.5 |
| Value per share in 2029 | $0 | $20.30 | $49.30 |
| **Return a year from $25.99** | **−100 %** | **−7.8 %** | **+23.8 %** |
| Highest price today that earns 10 % a year | $0 | $15.30 | $37.10 |

**The event most likely to break the base case** is Teva's launch. Revenue then falls 10 % a year and the margin drops to 32 %:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Teva launches in 2027, exit multiple 3 | −64 % | $0.90 |
| Base sales, margin stays at 43 %, exit multiple 3.5 | +0.9 % | $20.10 |
| Base business at today's own multiple of 5.4 | +12.5 % | $27.80 |

They are in `inputs-belbuca.json`, written before either file was run.

- **Exit multiple** follows the index's rule for patents that end near the end of the forecast. After 2029, Belbuca and Jornay have
  about three years of cover left, and Azstarys eight. I put 3.5 years of earnings on that. The last row shows that this choice
  decides the result.
- **Debt** is $1,168M: loans of $843M after December's payment, $279M of convertible notes, and $45M for the Jornay royalty still
  owed after 2029. Royalty payments before then are counted with interest.
- **Claims** of $53M are what it still owes for past purchases.
- **Cash** is $117M, after December's loan payment and $17M paid in October to end Nucynta royalties.
- **Shares** are 33.7M: October's count plus unvested stock.

## What would change the view

**It earns a fresh valuation, and may be attractive, if** regulators have still not approved a generic Belbuca by mid-2027 and Jornay
keeps growing more than 10 %. A price near $15 would also do it in the base case, but not if Teva launches.

**The view is too harsh if** any of these happens:
- Teva gives up its licence or its application;
- the company pays off loans faster than $66M a year from its own cash;
- Azstarys prescriptions grow more than 10 % a year.

**Next review:** late February 2027, with 2027 guidance, or on any approval of a generic Belbuca.

## Limits

- I could not check the state of Teva's application with the regulator.
- Conversion of the new notes above $32.25 would lower the bull case a little. The company bought protection against part of that.
- I assume no further purchases. The company has said it wants more.
- With this much debt, small changes in the margin or multiple move the share value a lot.
- Growth, margins and multiples are my judgement. The price is a Yahoo close.

## Sources

SEC EDGAR, CIK 1267565 (`facts.json` holds annual figures with accession numbers):
- Results for the quarter to 2026-09-30: 0001628280-26-070585; 10-Q: 0001628280-26-070589
- Guidance cut, 2026-08-06: 0001628280-26-053849
- Azstarys purchase, 2026-05-12: 0001104659-26-059018
- End of Nucynta royalties, 2026-10-19: 0001104659-26-116876
- Convertible notes, 2026-12-08: 0001104659-26-135409

Teva's licence: BioDelivery Sciences 10-K for 2021 (CIK 1103021), 0001103021-22-000051.
Management's comment: a published transcript of the 2026-11-05 call.
