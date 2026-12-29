# Finding 533 — What the December 28 discovery publications establish

**37 newly listed names, 16 result files and 15 publication commits count
different things.** The 17:30 Pacific window ended at 05:20 UTC on
December 29. This receipt compares the last preceding master revision
`b3c41a027` with `a849e33b0`, the last ledger update in the window. Commit
timestamps alone cannot establish when a push reached the remote.
It covers committed records only. It cannot certify how many attempts
started, failed, were refused or completed off-repository.

## Identities and chronology

Each row identifies the first commit adding the ADR and the first adding
`docs/evidence/FINDING-N/result.json`. Each ADR commit is a strict ancestor
of the corresponding publication. That verifies repository order only.
The CI column gives the GitHub **build** ID on the publication commit.
An asterisk marks cancellation. None is a research execution ID.

| ADR | Finding | Freeze | Publication | CI | Registered names or follow-up |
| --- | --- | --- | --- | --- | --- |
| 528 | 517 | 787c332bf | fd0de5551 | 52429488019 | slow_building, little_capacity, more_research |
| 529 | 518 | e7ac205d8 | 21611f571 | 52434143622 | energy_lag, metals_lag, farm_lag |
| 530 | 519 | c2786fe8e | 506867ef1 | 52435818073* | output_growth, quiet_growth, idle_plant |
| 531 | 520 | 431e97249 | c4f88519d | 52436624633* | ageing_demand |
| 532 | 521 | e337cc0df | e0d988cf2 | 52437456660* | state_customers, weak_dollar |
| 533 | 522 | 2f1fe50f8 | 80d370ce6 | 52440014145* | fed_day, report_days, fed_weeks |
| 534 | 523 | e3cd22855 | 0cef7836d | 52440837476* | gloomy_forecasts, doubted_shares, forecasters_disagree, easier_loans |
| 535 | 524 | 5a7cb9e3b | e403a008a | 52441798636* | bonds_on_top, bonds_when_paid, bonds_in_trend |
| 536 | 525 | ee1323f5a | bc0d5209b | 52442589569* | households_out, households_selling, few_new_shares, little_margin |
| 537 | 526 | bc0baab6d | d1a0726c2 | 52443582314* | bonds_in_trend follow-up abroad |
| 538 | 527 | ea93430b7 | cc20cb375 | 52444441140* | currency_carry, currency_trend, dollar_carry |
| 539 | 528 | a6ac900ad | 29c52137a | 52445229767* | bonds_in_trend fund follow-up |
| 540 | 529 | 7315de071 | c99a58015 | 52447046244* | junk_in_trend, mortgages_on_top, better_credit |
| 541 | 530 | 096337736 | 360b9b0b9 | 52451039600* | dear_insurance, puts_on_top, puts_when_dear |
| 542 | 531 | 38b40eda1 | a849e33b0 | 52453329833 | deals_on_top |
| 543 | 532 | 358a93d86 | a849e33b0 | 52453329833 | month_end_notes |

To reproduce without opening results, use Git log with the addition filter
on each path, then check ancestry with `git merge-base --is-ancestor`.
Compare only the name and setting columns of the two ledger snapshots
with the static dictionary keys in the 14 new [batch registrations](../../backend/scripts/idea_ledger.py).
Use IDEAS for announcement days and REASONS elsewhere. Replace spaces in
display names with underscores. All 37 keys are distinct and absent from
the earlier rows, with one setting each. Both note follow-ups reuse the
same decision, so they contribute no new ledger name. They still consume
evidence. Neither four countries nor two merger funds imply that many
independent decisions. Economic independence across names is unverified.

The ledger headers move from 139/179 to 176/216. Both include the same
quarantined ADR-518 entry. Excluding it gives 138/178 to 175/215 by
declaration only. Finding 518 above belongs to ADR-529. No quarantined
record was consulted.

## What remains unverified

- **Availability and rights.** ADRs 528, 530, 531 and 536 acknowledge
  revised inputs. Printed buyer tables, dated announcements and survey
  release conventions do not establish contemporaneous receipt of every
  input. Protocols rely on shared market or bill histories. ADRs 539–543
  also name Yahoo data. No acquisition or reuse permission follows from a
  checksum or a public URL. No complete dated source authorization and
  first-publication record was verified for any row.
- **Coverage and execution.** All 16 expected result paths exist. This
  audit read no result payloads. It cannot verify instrument or period
  completeness. There is no independently matched research run ID and
  terminal status per attempt in this comparison. Executed, refused and
  closed counts remain unknown, including any unreported attempts.
- **Evaluation.** The protocols describe transaction or financing costs
  and comparators. Those declarations establish no independent pass for
  costs, matched S&P 500 returns or an untouched holdout. In particular
  ADR-539 overlaps the earlier US history. Neither this receipt nor CI
  qualifies any candidate.
- **Authority.** No tracked data or workflow changes appear in the range.
  No admission or fill authority follows from a publication. External
  account activity was outside scope.

For the next authorized run, capture a producer receipt at start and
closure with the immutable protocol and source versions, availability
times, permitted uses, expected and observed coverage, decision key,
run ID, terminal reason and independent gate references. Join by that
ID before counting executions. Do not reconstruct missing runs from
these files or repeat any study to populate the record.
