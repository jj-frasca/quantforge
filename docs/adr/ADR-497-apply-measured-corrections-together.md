# ADR-497 — Apply every measured correction together on the shortlist

- **Status** Accepted
- **Date** 2026-12-24
- **Deciders** Claude session #447
- **Amends** ADR-495, ADR-496

## Context

ADR-490 forbids changing a published view, so each later correction became a
note on its own page. Each note states its effect alone. Sixteen of the 33
shortlisted pages now have at least one. A reader of the shortlist could not
see that several base cases fail once their notes are added up.

## Options considered

1. Publish new dated dossiers for the corrected companies. The price would be
   the same, and 16 extra folders would hide which figure was the first view.
2. Drop companies from the list when corrected figures fail. I had seen who
   would go before choosing the rule.
3. Save the corrections in a small file beside the inputs, and show a corrected
   result next to the published one. Chosen.

## Decision

`corrections.json` in a dossier folder may take off cash, add amounts owed and
lower the margins. It must give a reason. It can only lower a return.

A correction needs a filed figure behind it. A guess such as "if the business
needs $200M of cash" stays on the page and out of the file. Amounts that may
never be paid, such as disputed tax, count in full. The figure is therefore a
strict reading, not my best estimate.

The shortlist shows the base return and the worst stress return with the
corrections. The base margin also ends halfway to the five-year average when
that is lower (ADR-496). The two tests for joining the list still use the
published figures. The page says how many would pass both tests with the
corrections.

## Consequences

- Whoever finds a measured fault in a dossier adds it to the file as well as to
  the page.
- Companies whose profit has fallen do better in this test, because their
  average is above today's margin. That does not mean the profit will return.
- Risks nobody can size, such as the abuse claims at Bright Horizons, are not in
  the figure.
- To reverse, delete the module, the column and the `corrections.json` files.
