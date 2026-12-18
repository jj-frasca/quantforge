# ADR-478 evidence: what holders received when a class ended

- **Date:** 2026-12-18 (session #415)
- **Scope:** deal terms from SEC filings, and ADR-474 marks. No return, score or portfolio was computed.

## Result

144 share classes have no admitted June price at the end of at least one membership year.

| | Classes |
|---|---|
| Terms read from the target's closing filing (`terminals`) | 114 |
| &nbsp;&nbsp;valued: every share leg has an admitted mark | 98 |
| &nbsp;&nbsp;a share leg not yet priced | 15 |
| &nbsp;&nbsp;valued, but flagged far below the last mark | 1 |
| Not yet settled (`pending`) | 30 |

For the 98 valued classes, the value received divided by the class's last mark lies between 0.87 and
1.24, with a median of 1.00. A ratio below 0.7 is flagged by the builder. That flag caught an error
during entry: Progress Energy's 0.87083 Duke shares are already on Duke's basis after its 1-for-3
reverse split. Dividing by 3 gave 0.33.

The one flagged class is correct by the rule. Discovery Series C became one Warner Bros. Discovery share
on 2022-04-08. WBD has no admitted mark for 2022-04 to 2022-06, so the first mark is July's $15.00, against
Series C's last mark of $24.97 in March. The value sits in 2022-07, and the fall between April and July
is WBD's. Why those three WBD months are not admitted is an ADR-474 question still open.

**Unpriced legs.** The received class had no panel mark in the effective month. Canadian Pacific,
AstraZeneca, BAT, Encana, Bank of Montreal, Energy Transfer Partners, Coca-Cola European Partners and
Dell Class V were never in the S&P 500. AGL Resources, Teledyne, WestRock, Linde and Baker Hughes, a GE
company, joined later. DowDuPont (2017-09) and Kraft Heinz (2015-07) joined at the merger, but the panel
marks a class only from its first June as a member (2018-06 and 2016-06).
They need prices from the same fund filings, as in ADR-476.

**Pending.** 30 classes have no entry yet:
- elections with proration (El Paso, Time Warner Cable, Johnson Controls, Paramount);
- terms still to confirm (DuPont's 2017 ratio, Safeway's CVRs, Wyndham's class);
- classes whose closing filing uses other wording, such as schemes of arrangement and Irish
  combinations (Mylan);
- classes that may have kept trading after leaving the index (Apollo Education, QEP, Under Armour,
  Yahoo, which became Altaba);
- Discovery Series A, which continued as Warner Bros. Discovery under the same key, so there is no
  terminal event, only the three missing WBD marks;
- three bank failures: SVB, Signature and First Republic.

`terminals.json` lists the reason for each.

## Rules used in entry

- The first sentence stating what each share "was converted into the right to receive" is used. Exhibits
  that describe other securities (preferred stock, convertible notes, options) are not.
- Contingent value rights are valued at zero until paid (Furiex, Safeway, Celgene, Abiomed, Hologic).
- Payments with the combination are cash: Baker Hughes' $17.50 special dividend is in `cash`.

## Files

| File | Content |
|---|---|
| `terminals.json` | Terms per class with the filing link, and the pending list |
| `build_terminals.py` | Values each entry from ADR-474's marks and aliases |
| `values.json` | Value, month, last mark, their ratio, and any unpriced leg |
