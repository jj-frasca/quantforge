# ADR-512 — An itemised list behind each page's cash, debt and claims

- **Status** Accepted
- **Date** 2026-12-25
- **Deciders** Claude session #454, on Dot's review of 2026-12-25 23:22 UTC
- **Relates to** ADR-489, ADR-490, ADR-507

## Context

A company page boils its balance sheet down to four numbers: cash, debt, yearly interest and
the claims taken off in each case. Nothing records what is inside them. Dot's review found
three weak spots:

- **USANA:** the $354M of cash mixes $179M from the balance sheet, $16M from a building sale
  and $159M that Hershey has yet to pay.
- **Adient:** $94M owed to suppliers' banks sits inside a claims figure of $200M. The company
  already counts it in its bills to pay, so a later page could take it off twice.
- **Integra:** its interest-rate swaps end before its loans do, but the page has one yearly
  interest figure.

No double counting was proven. The risk is that nobody can check.

## Decision

A new page may carry a `ledger.json` next to its inputs. The command `ledger` checks it
against an inputs file and prints a summary. It writes nothing and changes no result.

Each item has one place: cash, debt, claims or working capital. Working capital counts as
nothing, because the page treats those bills as part of running the business. The checks:

- **Totals must match** the inputs exactly, for cash, for debt and for the claims of each case.
- **One item, one place.** Names, other names and parts may each appear once in the whole
  list. Parts must add up to their item.
- **Every item has a status:** reported, settled since the balance sheet, pending or modelled.
  The first three need a source, dated no later than the price.
- **Pending money belongs to a deal.** In a case where the deal closes, the page counts the
  payment and not the stake. Where it fails, it counts the stake and no payment.
- **A debt repaid since the balance sheet** needs both sides, the lower debt and the lower cash. The two must
  be equal after any stated premium or fee, and carry the same date.
- **An adjustment names its item** and cannot be larger than it. It cancels cash that a case
  does not expect, or charges bills that must be paid down.
- **Unknown amounts are listed.** They are never filled in.
- **An optional list of loans** gives the average yearly interest, with hedges ending on their own
  dates. It refuses a loan that matures, or an interest rate that runs out, without a stated next step.
  The average must be within $0.5M of the inputs.

## Options considered

1. **A separate optional file.** Chosen. Old pages, their results and the forecasts frozen by
   ADR-507 stay as they are.
2. **Change the scenario model** to take items and a yearly interest path. This would change how
   old results are computed, for a small gain in accuracy.
3. **Rewrite the old pages with lists.** The published inputs are records, so no.

## Limits

- The check proves that a list is consistent. It cannot show that a source says what the list
  claims, or that nothing is missing.
- Two items with unrelated names can still be the same debt.
- The model still charges the same interest every year.

## Correction of 2026-12-26

Dot tried to break the first version and got six wrong lists accepted. All are now refused, each with a
test:

- a repayment that raises cash, moves no cash or moves the wrong amount;
- the same loan listed twice;
- a loan smaller than its debt, or a debt without a loan;
- pending proceeds entered as debt;
- a loan that matured before the price date.

A repayment must also name the debt it cuts. Where a loan's book value differs from what is owed, the list must
state the difference. The summary shows cash already booked apart from pending cash. No page's inputs or results
changed. The command stays optional.

## How to reverse

Delete the module, the command and any `ledger.json`. No result depends on them.
