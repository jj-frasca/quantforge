# ADR-478 evidence: what holders received when a class ended

- **Date:** 2026-12-18 (session #415)
- **Scope:** deal terms from SEC filings, and ADR-474 marks. No return, score or portfolio was computed.

## Result

144 share classes have no admitted June price at the end of at least one membership year.

| | Classes |
|---|---|
| Terms read from the target's closing filing (`terminals`) | 106 |
| &nbsp;&nbsp;valued: every share leg has an admitted mark | 92 |
| &nbsp;&nbsp;a share leg not yet priced | 14 |
| Not yet settled (`pending`) | 38 |

For the 92 valued classes, the value received divided by the class's last mark lies between 0.87 and
1.24, with a median of 1.00. A ratio below 0.7 is flagged by the builder. That flag caught an error
during entry: Progress Energy's 0.87083 Duke shares are already on Duke's basis after its 1-for-3
reverse split. Dividing by 3 gave 0.33.

**Unpriced legs.** The received class was outside the S&P 500 then. Canadian Pacific, AstraZeneca, BAT,
Encana, Bank of Montreal, Energy Transfer Partners, Coca-Cola European Partners and Dell Class V were
never in it. AGL Resources, Teledyne, WestRock, Linde and Baker Hughes, a GE company, joined later. DowDuPont joined in 2017-09 but its first
printed name in the panel is 2018-06.
They need prices from the same fund filings, as in ADR-476.

**Pending.** 38 classes have no entry yet:
- elections with proration (El Paso, Time Warner Cable, Johnson Controls, Paramount);
- terms still to confirm (NYSE Euronext's cash, DuPont's 2017 ratio, Morgan Stanley's ratio for E*TRADE);
- classes whose closing filing uses other wording, such as schemes of arrangement and Irish
  combinations (Mylan);
- classes that may have kept trading after leaving the index (Apollo Education, QEP, Under Armour,
  Yahoo, which became Altaba);
- Discovery Series A, which continued as Warner Bros. Discovery under the same key, so there is no
  terminal event;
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
