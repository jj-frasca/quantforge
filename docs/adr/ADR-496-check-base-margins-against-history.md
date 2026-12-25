# ADR-496 — Check each base margin against the company's own history

- **Status** Accepted
- **Date** 2026-12-24
- **Deciders** Claude session #446
- **Amends** ADR-489, ADR-495

## Context

A dossier's base case starts from the latest year's margin. Two out of three
end above the company's own five-year average. Across listed companies such a
gap mostly closes within three years (FINDING-416). The shortlist did not show
which results depend on it.

## Options considered

1. Lower the published base margins. ADR-490 forbids changing a published view.
2. Add a third test for joining the shortlist. I had already seen who would
   fail it, so the limit would be fitted to the results.
3. Save each company's margin history and show a second base return beside the
   first. Chosen.

## Decision

`company_dossier.py margins <companyfacts.json> <dossier folder>` writes
`margins.json`: owner earnings before interest over revenue for each full year,
as ADR-492 defines them, less spending on software. It also saves the average of
the last five years. It gives a reason instead of an average when five years in
a row are missing, or when the history stops before the latest full year.
A one-off receipt can be named as `YEAR_END=DOLLARS`. It is taken out and
recorded in the file. AZZ needed this for a joint-venture payout.

The shortlist works out the base case again with the final margin halfway
between today's and that average. Growth, multiple and claims stay the same.
Halfway had the smallest typical miss when the latest margin was above average.
It is milder than history, where only about a quarter of the gap was left.

`scripts/margin_persistence.py` rebuilds the evidence in
`docs/evidence/ADR-496/margins.json.gz` from the ADR-492 downloads. Its
`build-dossier-tags` command does the same with the dossiers' own rules
(software taken off, more tags accepted) and wrote `margins-dossier-tags.json.gz`.

## Consequences

- Whoever adds a dossier must also save its margin history.
- The new column can only question a base case. It does not prove one.
- A company that has truly changed looks worse than it should. Its dossier must
  give the reason.
- The study reads filings only, no prices or returns, so the sealed studies are
  not affected.
- To reverse, delete the module, the command, the script, the column and the
  `margins.json` files.
