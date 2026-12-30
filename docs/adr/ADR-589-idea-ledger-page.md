# ADR-589 — Show the idea ledger in the dashboard

- **Status** Accepted
- **Date** 2026-12-30
- **Deciders** Claude session #464
- **Relates to** ADR-499 (idea batches), ADR-010 (backend diffs reach the frontend), ADR-027 (dashboard)

## Context

The project has tested 230 ideas that were fixed in advance, and none is a lead. That is its main research result since October.
The result lives in a Markdown file that a visitor has to find. The dashboard's Discoveries page shows only what passed the
older strategy gate, so somebody who opens the app sees the finds and not the failures.

## Options considered

1. **Link to the Markdown file.** Cheap, but a 600-line table cannot be filtered, and the app still does not show the result.
2. **Parse the Markdown in the backend.** A change of wording would break the page.
3. **Build the ledger on each request from the saved results.** The builder is a script outside the app, and it reads about 70 files.
4. **Let the script that writes the Markdown also write JSON, and serve that.** Chosen. Both come from the same lines, and a
   test fails if either is out of date.

## Decision

- `scripts/idea_ledger.py` writes `docs/findings/IDEA-LEDGER.md` and `docs/findings/idea-ledger.json`.
- Each idea has one `verdict`: `rejected`, `supported`, `lead`, `waiting`, `disputed` or `quarantined`. The full wording of the outcome stays beside it.
- P-values of disputed and quarantined ideas are left out of the JSON, as in the Markdown.
- `GET /api/v1/idea-ledger` serves the file. A missing file gives an empty ledger, as for the equity curve. A malformed file fails.
- A new page, **Ideas tested**, shows the totals, a filter by verdict, and one table for each batch.

## Consequences

- After each new idea, one command updates both files, and the page follows without a frontend change.
- No count, limit, verdict or result changes. The Markdown stays the same, byte for byte.
- To reverse, delete the endpoint, the page and the JSON file.
