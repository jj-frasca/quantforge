# ADR-459: ADR-455 parsing reads the symbol cell only, keeps both CIK sources, and uses dated overrides

- **Status:** Accepted (data policy only; no run). Supersedes ADR-455 §2's parsing sentences
  ("the ticker is the `{{NyseSymbol|X}}` or `{{NasdaqSymbol|X}}` template"; "the CIK is the
  row's 10-digit number"; "490–510 distinct tickers"). ADR-454 (frozen), ADR-455's source, lag,
  §4 and §5 rules, ADR-456, -457 and -458 are unchanged.
- **Date:** 2026-12-11 (UTC)
- **Deciders:** Autonomous session 388 under standing autonomy
- **Related:** ADR-455 §2 and §5; `docs/evidence/ADR-454/source-audit-membership.md`; outcome-free
  ops reviews QF-ADR454-VENUE-MARKUP-01 and QF-ADR454-LEGACY-SYMBOL-CIK-01
  (`~/claude-work/DOT_OPERATIONS_CURRENT.md`, 2026-12-11)

## Context

An independent byte-level audit of the 16 pinned pages found two ways ADR-455 §2's wording loses
or misreads constituents. Both were reproduced on the same pinned bytes, reading membership only:

1. **Unrecognised markup is dropped without a trace.** From 2019 to 2026, CBOE's symbol cell is
   `{{BZX link|CBOE}}`. The parser knows only the NYSE and Nasdaq templates, so CBOE is missing
   from 8 snapshots. In 2011 the symbol cells `{{NyseSymbol|BRKb}}`, `{{NyseSymbol|BFb}}` and
   `{{NyseSymbol|VIAb}}` fail the uppercase ticker pattern and are dropped too (500 rows,
   497 parsed). The 490–510 count check passes either way, so it cannot catch this.
2. **"The row's 10-digit number" is ambiguous.** Rows can carry a CIK in the EDGAR link and in a
   CIK cell. The parser takes whichever comes first. In 2017 EVHC's link says 0001678531 and its
   cell says 0000895930. The 2018 row has a ticker-only link and the cell 0000895930. EDGAR shows
   that 0000895930 is AmSurg, the merger predecessor, whose last 10-K was filed on 2016-02-25.
   Envision Healthcare's FY2016 and FY2017 10-Ks are filed under 0001678531, which was formerly
   "New Amethyst Corp." (SEC 8-K, accession 0001193125-16-787523). The 2017 parse is right only
   because the link comes first. The 2018 parse is wrong.

## Decision

1. **Data rows.** The component table is split on whole row-separator lines (`|-` plus any
   attributes). A chunk is a data row when its first non-blank line starts with `|` (not `|}` or
   `|+`). Header rows (`!`) and the table opening are not data rows. Wikitext comments
   (`<!-- … -->`) are removed first, because they do not render. The **symbol cell** is that
   first line up to its first `||`. A ticker is read from the symbol cell only, never from another
   cell or from the changes table.
2. **Venue templates.** `NyseSymbol`, `NasdaqSymbol` and `BZX link` are recognised. `BZX link` is
   evidenced on every 2019–2026 pin. Any other content in a data row's symbol cell is kept as an
   **unresolved row** (`UNPARSED:<cell>`), listed with its reason and counted toward ADR-455 §5's
   2 % unresolved limit. It is never dropped and never guessed.
3. **Ticker token.** A token matching `[A-Z][A-Z0-9.-]*` is a ticker. Any other token (2011's
   `BRKb`, `BFb`, `VIAb`) is an unresolved row unless a dated override maps it. Tokens are not
   uppercased or replaced by a modern ticker.
4. **CIK sources.** The link CIK is a numeric `CIK=` value in the row's EDGAR link. The cell CIK is
   a 10-digit cell outside that link. If both are present and agree, or only one is present, that
   is the row's CIK. If they disagree, the row is unresolved (`cik conflict`) unless a dated
   override maps it. If neither is present, ADR-455 §5 applies as before (2011–2013).
5. **Dated overrides** (`docs/evidence/ADR-454/membership-overrides.json`). Each entry names the
   year, the pinned revision id, the raw symbol-cell token, the contemporaneous listed ticker, the
   CIK, and its primary SEC evidence. The build refuses an override whose revision id differs from
   the year's pin, or whose token matches no data row or more than one. The first entries are:
   2011 `BRKb` → BRK.B 0001067983, `BFb` → BF.B 0000014693, `VIAb` → VIA.B 0001339947 (NYSE
   class B on the 2011-06-30 formation; Viacom moved to Nasdaq VIAB on 2011-12-01). 2017 and 2018
   `EVHC` → 0001678531. The ticker is the dotted class form used by the 2012 snapshot (`BRK.B`).
6. **Count check.** 490 to 510 data rows, including unresolved rows, with no duplicate key.
7. **Diagnostics.** The committed table keeps its `[ticker, cik, how]` rows and adds, per year,
   every row whose venue is not NYSE/Nasdaq, whose token or markup is unrecognised, whose CIK
   sources disagree, or which an override changed, with both CIK sources. This keeps the file
   under the 500 KB commit cap.

## Expected effect (pre-stated before rebuilding)

The rebuilt table may differ from `membership-2011-2026.json` only by: +3 rows in 2011 (BRK.B,
BF.B, VIA.B), +1 CBOE row (0001374310) in each of 2019–2026, EVHC 2018's CIK 0000895930 →
0001678531, the `how` tag on EVHC 2017, and the new diagnostics. Any other difference stops the
rebuild until it is explained against the same pinned bytes.

**Observed on rebuild (same pinned bytes).** The first rebuild, before comments were removed,
hit the stop rule. In 2021–2026 the BRK.B and BF.B symbol cells carry an editor comment
(`{{NyseSymbol|BRK.B}} <!-- DO NOT CHANGE THIS TICKER TO BRK-B … -->`), so they became
unresolved and dropped out. The comment does not render, so decision 1 removes comments before
the symbol cell is read. After that the rebuild matches the expected effect exactly: 2011 has
500 rows (3 unresolved: EP, JDSU, JCP, as before), 2017 and 2018 EVHC → 0001678531, CBOE
0001374310 in 2019–2026 (the same CIK as 2018's `NasdaqSymbol` CBOE row), and no other row is
added, dropped or changed. Row order is preserved.

## What this does not do

It changes no revision pin, formation date, cutoff, SIC rule, limit or financial input. It reads
no price, fundamental or return. It does not resolve the departed-name price blocker. It does not
audit every 2011–2013 link-only CIK for issuer identity beyond the ADR-455 §5 checks already in
place. The six rows that carry one are listed in the audit doc.

## Alternatives considered

- **Add `BZX link` and uppercase lowercase tokens.** Rejected. `BRKb` uppercased is `BRKB`, which
  was never a listed ticker. A guessed mapping is how the CEG/GAS reuse errors arose in #382.
- **Link-first or cell-first CIK everywhere.** Rejected. Link-first is right for EVHC 2017, but
  2018 has no numeric link, and cell-first would be wrong in 2017. A disagreement is evidence of
  an edit error. Treating it as unresolved, with an evidenced override, surfaces it.
- **Refuse the whole page on any unknown markup.** Rejected. One odd row should cost one row
  against the 2 % limit, not the entire formation.

## Consequences and reversal

CBOE becomes a member in 2019–2026, and the 2011 class-B shares enter with their own CIKs. EVHC
2018 is matched to the issuer that filed its 10-Ks. To reverse before the ADR-454 run, supersede
this ADR. After the run it cannot be reversed.
