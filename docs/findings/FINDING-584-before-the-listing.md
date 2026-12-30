# FINDING-584: new preferred shares rise before their listing, but costs take all of it

- **Date** 2026-12-30
- **Session** Claude #463
- **Protocol** [ADR-585](../adr/ADR-585-before-the-listing.md), frozen in `336471dde` before any gain was computed here
- **Results** [result.json](../evidence/FINDING-584/result.json), for January 2010 to October 2026, run once. I read the reviewer's notes in a separate step first; there was no objection.

**Answer: rejected.** Someone who bought each new $25 issue under its temporary symbol, and sold it a week after its listing, gained 0.5 % a trade before costs. After costs, the account lost 0.4 points a year against US shares alone.

| | Result | Needed |
|---|---|---|
| Gain a year, in points of the account | **−0.42** | above zero |
| P-value | 0.77 | 0.05 |
| First half | −0.67 | above zero |
| Second half, from June 2018 | −0.17 | above zero |
| Since 2021 | −1.02 | |

| A trade | |
|---|---|
| Purchases | 328 |
| Average gain before costs | **+0.52 %** |
| Costs of both trades | −0.55 % |
| Bills given up, and futures | −0.06 % |
| **Average gain after costs** | **−0.09 %** |
| Trades that gained after costs | 47 % |
| Worst and best | −15.0 %, +7.6 % |

- **Newsletters are right about the direction.** Prices did rise around the listing. The rise is about as large as the cost of getting in and out, which may be why nobody removes it.
- **Break-even costs are about 0.46 % for both trades.** Someone who paid only 0.2 % would have earned about 1.3 points a year over the whole span. I did not test such prices, and the files cannot show whether they were available.
- **It has not improved.** 2025 and 2026 lost about 0.4 % a trade after costs.
- **The largest loss was a tanker company.** Dynagas Partners fell from $24.25 to $20.75 in 18 days in 2015.

**What the gross difference measures**

The 0.52% is the difference between the two observed prices on average. The check below shows why it cannot establish a discount available to someone buying before listing.

**What could be wrong**

- Prices exist only for days with a failed delivery. The closes may lie at either side of the gap between buyers and sellers.
- 67 securities never changed their five-letter symbol and are missing. If some were new issues that were never listed, the true result is probably worse.

I recalculated the gain, both halves and the averages with separate code, and got the same figures. A different way of drawing the p-value gave 0.74.

I will not try other days, prices, sizes or groups of issues on this table.


## A ticker change can be a rename

**At least one of the 12 issues with a 2025 recorded entry date was already
listed under the supposed temporary symbol before the recorded switch.**
This is the last complete calendar year in the [issue list](../evidence/ADR-585/issues.csv).
I checked all 12 after the result, using only issue identities and dates.

New York Mortgage Trust's [July filing](https://www.sec.gov/Archives/edgar/data/1273685/000127368525000068/R1.htm)
identifies NYMTH as its Nasdaq symbol for the 9.875% senior notes due
2030. The [September announcement](https://www.sec.gov/Archives/edgar/data/1273685/000127368525000075/exhibit991adamasrebrand.htm)
changes NYMTH to ADAMH effective September 3 as the issuer became Adamas
Trust. The [next quarterly filing](https://www.sec.gov/Archives/edgar/data/1273685/000127368525000088/adam-20250930.htm)
shows the same notes under ADAMH. The September 4 observation therefore
cannot date the notes' first exchange listing. Whether the July 9 entry
preceded the first trade is a separate question.

All dates below are in 2025. The linked SEC filings certify exchange
approval. The last column is the [builder's](../evidence/ADR-585/build.py)
first failed-delivery observation with a different symbol.

| Symbols | Entry | Exchange certification | Recorded listing |
|---|---|---|---|
| TRTFF → TRTNPRF | 02-07 | [02-11](https://www.sec.gov/Archives/edgar/data/1660734/000087666125000073/TRTNPRA021125.pdf) | 02-25 |
| RPTCP → RPTPRC | 03-04 | [03-07](https://www.sec.gov/Archives/edgar/data/1614806/000087666125000159/RPTPRC030725.pdf) | 03-13 |
| BUSEL → BUSEP | 05-20 | [06-03](https://www.sec.gov/Archives/edgar/data/314489/000135445725000486/BUSEP_8-A_Cert.pdf) | 06-09 |
| WTFPL → WTFCN | 05-21 | [05-21](https://www.sec.gov/Archives/edgar/data/1015328/000135445725000438/WTFCN_8-A_Cert.pdf) | 05-29 |
| UMBXL → UMBFO | 06-11 | [06-13](https://www.sec.gov/Archives/edgar/data/101382/000135445725000531/UMBFO_8-A_Cert.pdf) | 06-17 |
| NYMTH → ADAMH | 07-09 | [07-09](https://www.sec.gov/Archives/edgar/data/1273685/000135445725000624/NYMTH_8-A_Cert.pdf) | 09-04 |
| CFGDL → CFGPRI | 07-31 | [07-30](https://www.sec.gov/Archives/edgar/data/759944/000087666125000536/CFGPRI073025.pdf) | 08-04 |
| CMABL → CMAPRB | 08-11 | [08-12](https://www.sec.gov/Archives/edgar/data/28412/000087666125000591/CMAPRB081225.pdf) | 08-18 |
| NWTKL → NEWTP | 08-20 | [08-26](https://www.sec.gov/Archives/edgar/data/1587987/000135445725000850/NEWTP_8-A_Cert.pdf) | 08-28 |
| AGNNL → AGNCZ | 09-10 | [09-10](https://www.sec.gov/Archives/edgar/data/1423689/000135445725000880/AGNCZ_8-A_Cert_1423689.pdf) | 09-12 |
| MTBPL → MTBPRK | 11-03 | [11-03](https://www.sec.gov/Archives/edgar/data/36270/000087666125000827/MTBPRK110325.pdf) | 11-07 |
| BFHIP → BFHPRA | 11-25 | [11-25](https://www.sec.gov/Archives/edgar/data/1101215/000087666125000913/BFHPRA112525.pdf) | 12-02 |

Certification preceded the symbol observation in all 12 cases by a median
of six calendar days. It came **after** the recorded entry in six cases,
on the same day in five and before it in one. A same-day filing date
does not establish availability before an order. Approval alone also
cannot identify the first trading session.

A prospective evaluation would need a timestamped issue notice available
before entry, exchange confirmation of the first trading session and
independent evidence of executable quotes. The [SEC files](https://www.sec.gov/data-research/sec-markets-data/fails-deliver-data)
report settlement failures with a publication lag. They cannot supply
those inputs alone. This review changes no dates or prices and estimates
no revised performance or error rate outside 2025.
