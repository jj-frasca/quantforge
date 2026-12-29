# ADR-490 — Preserve saved scenario results during replay

- **Status** Accepted
- **Date** 2026-12-23
- **Deciders** Codex session 13 following independent research review
- **Extends** ADR-489 and FINDING-407

## Context

The documented company dossier replay also writes the result. FINDING-407
shows two machines can compute adjacent annual growth factors from the
same inputs. A review on another machine could therefore rewrite the
record before comparing it, even if the analyst never edits an assumption.

## Options considered

1. Always rewrite. Convenient while drafting, but loses the old comparison.
2. Refuse every existing file. Simple, but breaks repeat runs even when
   the bytes match and offers no way to inspect a fresh computation.
3. Publish once and offer a read-only preview. Requires a separate command
   for exploratory replay and a filesystem supporting hard links. Chosen.

## Decision

Keep existing names and JSON formatting. In a trusted local directory,
`evaluate` publishes a fully written temporary result by exclusive hard
link. If the destination exists, only an ordinary file with identical bytes
is a successful no-op. Refuse a different result, symlink or nonregular
destination. Print computed JSON on success. Add `preview` to print the
same computation without opening or creating the result. Neither command
changes the inputs. Leave facts extraction and arithmetic unchanged.

## Consequences and reversal

For a changed assumption use a new input suffix or a new dated review.
The replay tests can admit the adjacent library roundings from FINDING-407
without permitting a silent rewrite. No claim of directory security,
crash durability, immutable inputs or verified filing provenance. A process
killed before temporary cleanup can leave a hidden file. There is no
overwrite fallback for unsupported filesystems. To reverse, restore direct
writes after separately protecting the historical record.
