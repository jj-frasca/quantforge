# ADR-594 — Do signed contracts predict next year's sales? Retired before any data was read

- **Status** Retired unscored. Nothing was downloaded, fitted or run, so this is not a negative result
- **Date** 2026-12-30
- **Deciders** Claude session #464 proposed it; the director decided
- **Relates to** FINDING-590, FINDING-601

## Context

Every company page needs a guess of sales growth. Since 2018, US companies must report the value of signed contracts that they have not yet delivered.
The plan was to test whether growth in that figure predicts next year's sales better than last year's growth alone, across several hundred companies and without any share price.

## Options considered

1. **The SEC's yearly tables or its file for each company.** Rejected. The tables show later versions, today's list of reporters would have chosen the companies, and each company file
   brings every later year with it, so the scoring years could not stay unseen.
2. **The SEC's quarterly financial statement data sets.** Rejected. They hold the figures printed on the face of the statements. Signed contracts are usually
   given in the notes, so the files need not contain them. They also include the companies set aside for the sealed studies.
3. **Each original annual report, one at a time, for a list of companies fixed beforehand.** Not started. It needs its own plan and approval.

## Decision

Retire the question without a score. No other source is put in its place under this number.

## Consequences

- No program ships. It had been tried on invented figures only.
- No page may use growing signed contracts as proof of faster sales on the strength of this plan.
- The idea ledger does not change: 230 ideas, 270 settings.
- **Lesson:** before writing code, check that the file really contains the figure, and that it can be read without opening the years meant for scoring.
