# ADR-478 evidence: what holders received when a class ended

- **Date:** 2026-12-18 (session #415)
- **Scope:** deal terms from SEC filings, and ADR-474 marks. No return, score or portfolio was computed.

## Result

140 share classes have no admitted June price at the end of at least one membership year.

| | Classes |
|---|---|
| Terms read from the target's closing filing (`terminals`) | 127 |
| &nbsp;&nbsp;valued: every share leg has an admitted mark | 102 |
| &nbsp;&nbsp;lower bound: base terms valued, a contingent right left at zero | 5 |
| &nbsp;&nbsp;a share leg not yet priced | 20 |
| Not yet settled (`pending`) | 13 |

For the 102 valued classes, the value received divided by the class's last mark lies between 0.87 and
1.24, with a median of 1.00, apart from Discovery Series C (0.73, below). A ratio below 0.7 is flagged by the builder. That flag caught an error
during entry: Progress Energy's 0.87083 Duke shares are already on Duke's basis after its 1-for-3
reverse split. Dividing by 3 gave 0.33.

Discovery Series C became one Warner Bros. Discovery share on 2022-04-08 and is valued at WBD's April
mark ($18.15, 0.73 of its last mark). Until session 416 WBD had no admitted mark for April to June 2022,
so the value fell in July at $15.00 (0.60); an ADR-474 alias fix restored those months.

**Unpriced legs.** The received class had no panel mark in the effective month. Canadian Pacific,
AstraZeneca, BAT, Encana, Bank of Montreal, Energy Transfer Partners, Coca-Cola European Partners and
Dell Class V and Enbridge were never in the S&P 500. AGL Resources, Teledyne, WestRock, Linde and Baker
Hughes, a GE company, joined later. DowDuPont (2017-09), Kraft Heinz (2015-07), Fox Corporation (2019-03) and Smurfit
WestRock (2024-07) joined at the merger, but the panel marks a class only from its first June as a member.
They need prices from the same fund filings, as in ADR-476.

**Pending.** 13 classes have no entry yet:
- elections with proration whose result for holders who did not elect is not stated exactly (El Paso,
  Time Warner Cable, Johnson Controls, Paramount, Andeavor, Broadcom);
- terms still to confirm (Mylan's exchange into Viatris);
- classes that kept trading but have a single-family or no June mark (QEP, Under Armour class C, and
  Yahoo, which became Altaba). Apollo Education, Newell and Wyndham were in this group until ADR-474's
  third revision gave them June marks;
- three bank failures: SVB, Signature and First Republic.

`terminals.json` lists the reason for each.

## Dates and checks (revision 1)

Each entry's `date_basis` says where its date comes from: `legal` (33, the date the merger took effect,
read in the filing), `stated` (69, a date the filing gives next to closing wording) or `filing` (12, the
filing's own date, an upper bound). Using filing dates moved three values into the wrong month:
Goodrich (2012-07-26, not August), Dow (2017-08-31, not September) and Cooper (2012-11-30, not December).

`check_sources.py` now finds every entry's cash, ratio and date in its own source filing. It found one
wrong entry: Forest Laboratories carried the terms Forest paid for Furiex ($95 plus a CVR). Forest
holders who did not elect received $26.04 and 0.3306 of an Actavis plc share; the entry now says so.
A value close to the last mark does not prove an entry right: the wrong Forest terms gave 0.96.

## Rules used in entry

- The first sentence stating what each share "was converted into the right to receive" is used. Exhibits
  that describe other securities (preferred stock, convertible notes, options) are not.
- A contingent value right is left at zero, and the entry's status is `lower bound`, not valued
  (Celgene, Abiomed, Hologic, Walgreens, Safeway). The acquirer's accounting fair value is not used.
- All share legs are valued in one month: the first month on or after the effective date in which
  every leg has an admitted mark.
- Payments with the combination are cash: Baker Hughes' $17.50 special dividend is in `cash`.
- A leg's `less` is the part of each old share exchanged before it. For 21st Century Fox (2019-03),
  0.263183 of each share became 1/3 of a new Fox share, and the remaining 0.736817 took 0.4517 Disney
  shares each, so an old share received 1/3 Fox plus 0.33282 Disney.

## Files

| File | Content |
|---|---|
| `terminals.json` | Terms per class with the filing link, and the pending list |
| `build_terminals.py` | Values each entry from ADR-474's marks and aliases |
| `values.json` | Value, status, effective date and its basis, valuation month, last mark, their ratio, any unpriced leg |
| `check_sources.py` | Prints any entry whose cash, ratio or date is not in its own source filing |
