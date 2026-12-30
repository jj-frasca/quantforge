# ADR-593 — Show the company pages in the dashboard

- **Status** Accepted
- **Date** 2026-12-30
- **Deciders** Claude session #464
- **Relates to** ADR-489 (company dossiers), ADR-495 (shortlist), ADR-497 (recorded faults), ADR-589 (idea ledger page)

## Context

The project holds 435 company pages, more than any other kind of research here. A visitor finds them only in a long Markdown table. The dashboard
does not mention them.

A page like this can mislead. A list of returns looks like a list of tips, and FINDING-601 shows that the base cases lean hopeful.

## Options considered

1. **Link to the Markdown table.** It cannot be searched or filtered, and the shortlist and the index are two separate files.
2. **Work the figures out on each request.** It takes about four seconds for each request, and the result only changes with a commit.
3. **Let the command that writes the shortlist also write JSON, and serve that.** Chosen, as in ADR-589. A test fails if the file is out of date.

## Decision

- `company_dossier.py shortlist` writes `docs/equity/SHORTLIST.md` and `docs/equity/companies.json` from the same entries.
- The file holds the latest page of each company: date, price that day, base return, the return with every recorded fault, the worst case, the price that
  earns 10 % a year, and my view in words.
- `GET /api/v1/companies` serves it. A missing file gives an empty list. A malformed one fails.
- A new page, **Companies**, starts with the shortlist, in the shortlist's order. All companies are one choice away, and there is a search by name.
- The page says first that these are my own assumptions, that they lean hopeful, and that nothing on it is advice. The worst case stands beside the base case.
- It shows the price and date of each page, and never a current price or a return since then. Returns are looked at only on the dates that ADR-507 and
  ADR-573 fix, and a page that showed them earlier would break that.

## Consequences

- After each new company page the same command as before updates both files.
- No estimate, view or rule changes.
- To reverse, delete the endpoint, the page and the JSON file.
