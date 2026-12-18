# ADR-478 evidence: what holders received when a class ended

- **Date:** 2026-12-18 (sessions #415-416)
- **Scope:** deal terms from SEC filings, and ADR-474 marks. No return, score or portfolio was computed.

## Result

140 share classes have no admitted June price at the end of at least one membership year.

| | Classes |
|---|---|
| Terms read from the target's closing filing (`terminals`) | 131 |
| &nbsp;&nbsp;valued: every share leg has an admitted price | 122 |
| &nbsp;&nbsp;lower bound: base terms valued, a contingent right left at zero | 5 |
| &nbsp;&nbsp;a share leg not yet priced | 4 |
| Not yet settled (`pending`) | 9 |

For the 122 valued classes, the value received divided by the class's last mark lies between 0.87 and
1.24, with a median of 1.00, apart from Discovery Series C (0.73, below). A ratio below 0.7 is flagged by the builder. That flag caught an error
during entry: Progress Energy's 0.87083 Duke shares are already on Duke's basis after its 1-for-3
reverse split. Dividing by 3 gave 0.33.

Discovery Series C became one Warner Bros. Discovery share on 2022-04-08 and is valued at WBD's April
mark ($18.15, 0.73 of its last mark). Until session 416 WBD had no admitted mark for April to June 2022,
so the value fell in July at $15.00 (0.60); an ADR-474 alias fix restored those months.

**Legs priced from fund rows (revision 2).** 16 entries received a class that had no panel mark
in the effective month. Some were never in the S&P 500 (Encana, Bank of Montreal, Coca-Cola European
Partners, Dell Class V, Enbridge). Some joined later (AGL Resources, Teledyne, WestRock, Linde, Baker
Hughes, a GE company). Others joined at the merger, but the panel marks a class only from its first June
as a member (DowDuPont, Kraft Heinz, Fox Corporation, Smurfit WestRock). These legs are priced from
ADR-474's fund filings when two families agree, in the effective month or the two months after it.
`priced_from_fund_rows` names them. Four entries took a later month: Dow and DuPont (2017-09), Encana
(2019-04) and Coca-Cola European Partners (2016-07). Their values relative to the last mark run from 0.97
(Teledyne) to 1.13 (Kraft, whose $16.50 special dividend is in cash).

**Unpriced legs (4).** Only one fund family prints Canadian Pacific (2021-12) and Energy Transfer
Partners units (2012-10). AstraZeneca and BAT were received as ADSs. Fund schedules print ADSs and
ordinary shares under one name, at prices that differ by the depositary ratio: AstraZeneca appears at
about $117 and $58 in 2021-08. So a depositary leg is not priced from fund rows.

**Elections settled from the filed results.** Holders who made no election received a fixed
package in Time Warner Cable ($100 + 0.48908178 New Charter, from Charter's closing 8-K), Johnson
Controls (cash was undersubscribed, so $5.7293 + 0.8357 Johnson Controls plc) and Paramount (Class B
non-electors kept one Paramount Skydance Class B share; only cash electors were prorated). Mylan's successor 8-K (Item 3.03) states one Viatris share per Mylan share.

**Pending.** 9 classes have no entry yet:
- elections whose result for holders who did not elect is not stated exactly: Andeavor's release
  gives only "approximately 87%" in MPC stock, Broadcom's gives "approximately $51.4829 + 0.0242"
  Broadcom Limited shares, and El Paso's package includes Kinder Morgan warrants, which have no price
  here;
- classes that kept trading but have a single-family or no June mark (QEP, Under Armour class C, and
  Yahoo, which became Altaba). Apollo Education, Newell and Wyndham were in this group until ADR-474's
  third revision gave them June marks;
- three bank failures: SVB (its Chapter 11 plan cancelled the common stock with no distribution), and Signature and First Republic (FDIC receiverships, with no EDGAR filings). How a failure enters the return needs its own decision first.

`terminals.json` lists the reason for each, and its ADR-478 kind: `acquired` (Andeavor, Broadcom, El
Paso), `still_trading` (QEP, Under Armour class C, Yahoo) or `failed` (the three banks).

## Dates and checks (revision 1)

Each entry's `date_basis` says where its date comes from: `legal` (46, the date the merger took effect,
read in the filing), `stated` (73, a date the filing gives next to closing wording) or `filing` (12, the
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
  every leg has a price, from the panel or (within two months after the effective month) from fund rows.
- A leg's `class` and `aliases` choose fund rows: Dell's Class V is printed as "dell technologies inc
  vmware" by some families. `depositary` marks an ADS leg, which fund rows never price.
- Payments with the combination are cash: Baker Hughes' $17.50 special dividend is in `cash`.
- A leg's `less` is the part of each old share exchanged before it. For 21st Century Fox (2019-03),
  0.263183 of each share became 1/3 of a new Fox share, and the remaining 0.736817 took 0.4517 Disney
  shares each, so an old share received 1/3 Fox plus 0.33282 Disney.

## Files

| File | Content |
|---|---|
| `terminals.json` | Terms per class with the filing link, and the pending list |
| `build_terminals.py` | Values each entry from ADR-474's marks and aliases, and from its filings for legs outside the panel. From backend/: `PYTHONPATH=.:../docs/evidence/ADR-476:../docs/evidence/ADR-474 uv run python ../docs/evidence/ADR-478/build_terminals.py <ADR-474 filings dir>` |
| `values.json` | Value, status, effective date and its basis, valuation month, last mark, their ratio, any unpriced leg |
| `check_sources.py` | Prints any entry whose cash, ratio or date is not in its own source filing |
