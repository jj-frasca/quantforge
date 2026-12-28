# Finding 504 — Duplicate split instructions can create sale proceeds

The [original split comparison](FINDING-502-forward-split-funding.md)
still reconciles. Three malformed inputs could nevertheless make the
account sell units without a supported delivery. Independent review
QF-262 identified them. All three regression tests failed on 2a503e185
before the correction, with the other 38 focused cases passing.

## Dollar effect on the original account

Repeat the two-for-one split with spaces around the same event ID on
the next session. The ledger starts the sale with 400 units instead of
200. Closing at 160 implies selling 240 at $5. After the same 10 basis
points, the claim jumps from $199.80 to $1,198.80. The $999 difference
is fictitious. A second occurrence cannot be distinguished from a new
event by silently removing spaces. Split paths now require unpadded
event IDs, including ordinary distributions. Classes remain independent.

## When shares may be sold

- A morning label for delivery and an afternoon label for the split
  could turn one day into two sessions. The same trick could separate
  a dividend ex-date from its split date. Split calendars and effective
  sessions now require dates without intraday timestamps.
- A two-for-one ratio on 1.25 shares yields 2.5 mathematically. Treating
  the last half as immediately saleable assumes a fractional settlement
  rule. Check delivery before the sale, even when the closing position
  is whole. A verified 1.5 to 3 transformation still passes.

## Scope

The offline packet replay reproduced the original and corrected journals
and the reverse patch matched the original files. Independent review and
the new tests cover only the synthetic account in [ADR-526](../adr/ADR-526-forward-split-funding.md).
The reader cannot authenticate class identity, publication, receipt,
revisions, actual delivery or the completeness of a split history.
There was no issuer or account replay, market observation, holdout use
or strategy trial. No actual frequency, savings or alpha was established.
