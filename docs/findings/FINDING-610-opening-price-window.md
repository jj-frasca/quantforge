# FINDING-610 — The opening command requested prices from the test period

[ADR-507](../adr/ADR-507-forward-test-of-company-estimates.md) needs a
31 December 2026 close to bridge each published estimate to the start of
its forward measurement. The first measured month is January 2027. The
opening command is intended to run in early January.

At cb7f386b1 a synthetic vendor intercepted the command's request. It
specified a start of 8 December 2026 and requested corporate actions,
but supplied no end. A January capture could therefore retrieve January
prices before any scheduled look. The table selected the right day.
The problem was what the command asked to receive. No evidence here
establishes that a future price was seen or a forecast changed.

## Why both inputs matter

A vendor can restate an old close after a split. Simply ending the request
on 31 December would lose the check for a later split between then and
the source snapshot. The [opening command](../../backend/scripts/frozen_opening_prices.py)
now accepts separate local files. It never requests market history.
Independent review required explicit coverage even for a company with
no split. The [synthetic command tests](../../backend/tests/unit/test_frozen_opening_prices.py)
exercise that boundary without the actual list or a provider.

## Capture procedure

Keep the opening on hold until the source, permitted use and retention,
share identity, units, completed closes and split coverage have been
independently checked before viewing estimates. No provider is approved
by this change. Have the authorized custodian supply only these two local
CSV exports, outside the repository. Do not give the command an unfiltered
price history. Schema checks after reading cannot prevent an initial look.

- `symbol,date,price,as_of,source` contains one 31 December 2026 close per
  quoted share class. Use the estimate's share units. `as_of` is the actual
  date of the price snapshot, including any retrospective restatement.
- `symbol,start,through,split_count,source` contains one split-only coverage
  record per quoted class. Require coverage from 8 December 2026 or earlier
  through at least the corresponding snapshot, inclusive. Zero means the
  custodian verified no splits. Never turn a missing record into zero.
- Use ISO calendar dates in New York, the quoted symbol (HEI-A for HEI,
  hyphens for dots), and a source reference identifying the retained
  evidence. The command checks the declarations. It cannot authenticate
  a source or prove its completeness. Preserve both exports locally.

From `backend/`, with the three paths set outside the repository, prepare
the table once. Check every flagged move over 12% before recording it.

```sh
PYTHONPATH=. uv run python scripts/frozen_opening_prices.py "$OPENING" --closes "$CLOSES" --splits "$SPLITS"
# Only after independent review of the opening file
PYTHONPATH=. uv run python scripts/forecast_record.py opening "$OPENING"
```

A split still stops preparation. Do not replace a company, date or class.
The original symbol order, factor-of-three check, checksum command,
look dates, inference and exit rules stand. No opening file, price,
return, new trial or alteration to either frozen forecast list followed
from this synthetic check.
