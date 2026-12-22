# ADR-482 independent result review

**Verdict: APPROVE COMPLETE_GENERATED_ENVELOPE_ONLY.**

I audited retained raw artifacts only; I did not rerun any registered cell or invoke the parser.
The fixed root has one durable STARTED and one matching COMPLETE event for each of the six cells,
in the approved canonical order, with distinct child PIDs, exit 0 and no resource failure reason.
Each raw stdout JSON exactly equals its corresponding embedded measurement, each stderr is empty,
and complete.json reproduces the six completion events exactly. The three repository receipt copies
are byte-identical to the original root. All frozen production/runner/protocol/lock file hashes still
match the current files and the approved runner/protocol identities. No rerun, repaired fixture,
changed geometry or later selected scale is reflected in this retained attempt.

Independent artifact audit checked every generated archive hash and ZIP byte length, decoded member
lengths, manifest hash and geometry equality. Streaming through the retained invented TSVs separately
from the production parser verified exactly 12 NUM fields, n/4 unique original 10-K submissions per
quarter, SIC 2834, identities distinct across quarters, and exactly the four prescribed valid standard
US-GAAP facts and contexts for every submission. This is an artifact integrity audit of existing
fixtures, not a new capacity measurement. Expected filing/SIC/distinct-CIK counts equal q*n/4 and all
raw values_match flags are true. Raw ordered snapshot identities match each verified manifest.

| Quarters | NUM rows/quarter | Filings and SIC records, each | Decoded bytes, total | Peak MiB | Child wall seconds |
|---|---|---|---|---|---|
| 1 | 10,000 | 2,500 | 804,588 | 129.71 | 1.924 |
| 1 | 50,000 | 12,500 | 4,057,088 | 205.25 | 2.500 |
| 1 | 100,000 | 25,000 | 8,169,588 | 301.49 | 3.050 |
| 4 | 10,000 | 10,000 | 3,218,352 | 135.47 | 2.285 |
| 4 | 50,000 | 50,000 | 16,228,352 | 234.06 | 4.611 |
| 4 | 100,000 | 100,000 | 32,678,352 | 358.93 | 7.319 |

MiB uses 1,048,576 bytes. All final absolute peak values and sampled peaks are below 1 GiB and all
child walls are below 60 seconds. The reviewed runner enforces the 600-second total ceiling at
start, during child polling and final acceptance. There is no separately persisted whole-attempt
elapsed scalar; do not invent one from summing child walls, which omits fixture generation and
other parent work. Import-baseline values are high-water marks near 113 MiB, not exact incremental
allocations. The largest case has 8,169,588 decoded bytes per quarter and 32,678,352 total, with
1,699,703 compressed bytes across four archives. These are generated-law figures only.

The retained measurements answer the registered software question within six fixed geometries.
They do not establish real-corpus row/tag/decoded-size geometry or resource feasibility for 70 real
quarters. No quantitative comparison with Dot's different _rows fixture law is warranted. A future
owner needs actual geometry and designated-worker scratch/descriptor/memory preflight in addition
to source/method review, operational host/account/canonical receipt and accepted freeze. No real
source metadata/content or economic payload was opened; only invented artifact facts were audited.
No rank, GP ratio, portfolio, calibration or strategy evaluation ran. Six capacity cells, zero new
economic trials, selections or untouched OOS windows. Alpha evidence remains unchanged.

## Retained receipt SHA-256

- `frozen.json`: `ba9e71187cecbbc93cdce6941c162ae817744276f108657bc66a6dda0259d302`
- `complete.json`: `5d14e87a6bc96810c8da6fe6b0d6083c844d92fe66a3625a66252efe95a9a501`
- `events.jsonl`: `d9f148b6b6110c28e6e2b694d159fad5466d6ef4f0df376f4389084a326e8ba7`

Full project gate, final documentation/hash review, publication and hosted CI remain parent duties.
