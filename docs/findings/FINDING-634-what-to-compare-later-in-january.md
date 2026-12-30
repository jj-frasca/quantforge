# FINDING-634: What to compare when nine companies report later in January

- **Date** 2026-12-30
- **Session** Claude #466
- **Data** Results releases of nine companies that already have a page, January to December 2026 (SEC); no share price
- **Follows** [FINDING-621](FINDING-621-what-to-compare-in-january.md), the same sheet for early January

**Three marks sit at the edge of what the company itself expects.** SLM's forecast implies write-offs of 2.7 % to 3.2 % for the last quarter, and its page calls 2.8 % for two quarters a broken case.
Concentrix says its sales may fall 5 %, which is exactly its mark. Phoenix Education's forecast allows a fall of 4.6 %, and its mark is 5 %. For these, reaching the mark would be bad news, but no surprise.

## The sheet

| Company, likely date | The same quarter a year earlier | What the company expects | The page's mark |
|---|---|---|---|
| [Phoenix Education](../equity/PXED-2026-12-24/README.md), mid-January | Sales $262.0M; 85,600 students | $970M to $1,000M for the year, 1.7 % to 4.6 % less | Down more than 5 % for the year: under $966M |
| [Concentrix](../equity/CNXC-2026-12-23/README.md), mid-January | Sales $2,553M, up 3.1 % before currency changes | Down 3 % to 5 % before currency changes | Down 5 % or more in a quarter |
| [Vail Resorts](../equity/MTN-2026-12-24/README.md), mid-January | Visits down 20.0 %, lift revenue down 1.8 % to January 4 | Resort EBITDA of $805M to $865M for the year | Under $780M for the year |
| [Insteel](../equity/IIIN-2026-12-28/README.md), mid-January | Gross margin 11.3 %; sales $159.9M | No forecast; margin 10.0 % last quarter | Still near 10 % in the June quarter |
| [SLM](../equity/SLM-2026-12-24/README.md), late January | Write-offs 2.42 % of loans in repayment | $400M to $420M of write-offs in 2026 | Above 2.8 % for two quarters |
| [Polaris](../equity/PII-2026-12-23/README.md), January 26 | $0.08 a share; sales $1,921M | $3.50 to $3.60 a share for 2026 | 2027 forecast under $2.75 without refunds |
| [Cimpress](../equity/CMPR-2026-12-23/README.md), late January | Growth without purchases 4 %; adjusted EBITDA $138.8M | At least $520M of EBITDA for the year | That forecast is cut, or growth under 1 % |
| [Levi's](../equity/LEVI-2026-12-23/README.md), late January | Own-store sales up 10 % before currency changes | Own-store sales up by a middle single-digit rate | Comparable sales fall for two quarters; 2027 margin forecast under 12 % |
| [ManpowerGroup](../equity/MAN-2026-12-24/README.md), late January | Operating cash $179M; gross margin 16.3 % | $1.03 to $1.13 a share | Cash under $150M; margin under 15.5 % |

## How to read them

- **SLM.** It wrote off $292M in nine months, so the forecast leaves $108M to $128M for the last quarter. The mark is about $112M. The second quarter, at $113M, was also near it, but the third, at $90M, was well under.
  One quarter above 2.8 % is therefore likely and does not break the case. The 2027 forecast decides whether a second follows.
- **Concentrix.** Its range is the first test, and the forecast for 2027 the second. A fall near 3 % would be the better end. Against the dollar figure a year ago the range is a fall of 3.6 % to 5.6 %, because currencies now work against it.
- **Phoenix Education.** At the yearly rate it expects, the first quarter would bring $250M to $258M. Fuel50, bought on September 30, is in this year's figures and not in last year's, so the university alone is doing a little worse than the total shows.
- **Vail Resorts.** Last winter started with one of the worst early snowfalls in the West in over 30 years. Visits must rise 25 % just to return to the winter before. A rise of 10 % would sound good and still be weak. Lift revenue barely
  fell last year, because pass money is spread over the season, so it will rise much less than visits.
- **Insteel.** The winter quarter is usually weak, but a year ago it reached 11.3 %. Compare with that and with last quarter's 10.0 %. The page waits for June before it calls the case broken.
- **Polaris.** The forecast leaves $0.32 to $0.42 a share for the last quarter, against $0.08 a year ago. About $1.09 of the year comes from tariff refunds. Without them 2026 brings $2.41 to $2.51, so the $2.75 mark already asks for growth in 2027.
- **Cimpress.** The December quarter is its largest. The page took the $520M from press reports, not from a filed release, so read the company's own document first.
- **Levi's.** Comparable sales grew at a high single-digit rate a year ago and were flat last quarter. This is a hard quarter to beat, and a small fall would be the first of the two that the mark needs.
- **ManpowerGroup.** Gross margin was 15.9 % last quarter, only 0.4 points above the mark. Sales in France fell 1.9 % before currency changes, against 3.4 % a year ago. Cash matters most: operations used $137M in nine months.

No input, target or view changes.

## Limits

- The figures are the companies' own adjusted ones and leave out costs they call one-off.
- Only Polaris's date is confirmed. The others follow last year's dates, between 13 and 29 January.
- SLM divides by its average loans over the quarter. I used the loans at the end of September, so the percentages can be off by about 0.1 points.

Arithmetic: [`january2.py`](../evidence/FINDING-634/january2.py).

Sources, SEC results releases (form 8-K): Phoenix Education 2026-01-13 and 2026-11-03; Concentrix 2026-01-13 and 2026-09-29; Vail Resorts 2026-01-15 and 2026-12-09; Insteel 2026-01-15 and 2026-10-22;
SLM 2026-01-22, 2026-04-23, 2026-07-23 and 2026-10-22; Polaris 2026-01-27, 2026-04-28, 2026-07-28 and 2026-10-27; Cimpress 2026-01-28; Levi Strauss 2026-01-28 and 2026-10-07; ManpowerGroup 2026-01-29 and 2026-10-15.
