# Independent final review — FINDING-385

Decision: APPROVE publication as QUALIFIED IMPLEMENTATION CHARACTERIZATION.
Do not describe this as exact pre-registered protocol conformance, a new economic
experiment, provider/production recovery, or a release recommendation.
Reviewer: research-expert child agent, separate from the evaluator.

Reviewed final artifacts (SHA-256):
- run.py: 91397b00cbb938411d68b9bffb9077afc6eea680ac8b7e6888ba48a2c4c2f6c7
- check.py: 3bb77cac0d29b8c1ef643fb693d123915cfda47b3149c1d4831c634d90b81e3c
- result.json: 910beb0c0877cc69914870732a289717abe7cdcc2d9f5263a5548c0564c9fa89
- synthetic-artifacts.json.gz:
  34aa99b00f0770031ea0102857bfd63f901d21c5342693380b2b14ddb1d29275
- unchanged protocol.md:
  4b3c647b9e5bc6f5c0b6fbaa2e0d6755257945335eedee3590420144d2011c94

Independent reproduction: executed the identical actual harness with denied
sockets into /tmp/qf-w51-s6-independent-review-run; terminal exit 0. All five
cases, requests, proposal source hashes, shared module hashes and revision match
run1 exactly. Input CSV bytes, frozen fields and every synthetic score economic
field and curve match exactly across independent executions. Evidence UUIDs,
check clocks and fixture Git revisions vary; no whole-bundle byte equality is
claimed. The exact final checker passed with backend/.venv/bin/python.

A separate stdlib audit (/tmp/qf-w51-s6-independent-audit.py) re-read all ten
retained bundles, independently verified before/result/input SHA-256 values,
compared each persisted before/result curve by New York date, checked frozen
fields, and matched every recorded proposal and shared-module hash to Git and
the actual runtime file. It returned terminal exit 0. No raw production book,
actual market data, provider, broker, credential, workflow or sealed root was used.

Observed revised outcomes are True only for preserved-prefix and repriced-date
controls. Known-date loss, internal insertion and undated legacy history all
produce False. Former COMPLETE remains True in all five. The two versions'
scored curves match within each pair. Revised source reach and post-freeze
measurement are true throughout, independently of the history verdict.
These are proposed evidence-claim differences, not changed strategy economics.

Two qualifications are mandatory:

1. The written protocol specified every one of the 60 labels at 05:00 UTC. The
   actual harness uses New York midnight: pre-November-1 warmup labels are
   04:00 UTC. The reviewer found this discrepancy after execution. All actual
   post-freeze dates Dec2–Dec14 have the promised 05:00 UTC stamp, as do the
   Dec8 witness, baseline end and target end. Date membership/order, request
   inclusion and the input numeric sequence preserve the relevant geometry;
   the warmup-hour difference does not cross the Dec1 freeze or either request
   bound. This explains why the implementation characterization is useful but
   DOES NOT erase the deviation. Do not edit the original protocol, repair the
   fixture, run a corrected geometry, or claim exact preregistration compliance.

2. The first checker wrongly required zero surviving-value revisions for loss
   and insertion. Actual date removal/addition changes the strategy/compounded
   path, yielding three changed retained points in each. The original protocol
   required an independently computed revised-value count and never prescribed
   zero for those cases. Retaining check-before.py and explicitly recording this
   post-observation checker correction is appropriate. The final checker uses
   the stored curves to recompute the count; observed counts 0/3/3/4/0 are
   descriptive outcomes for preserved/lost/inserted/repriced/legacy. Primary
   verdicts, fixture values/dates and candidate code were not weakened or changed.
   This is not a clean initial all-checks-pass result.

No further error-path series is justified by this finding. The bounded revised
proposal now has independent pipeline-level evidence on its new history claims,
subject to the qualifications above. Dot's merge/run decision, PR128 cutoff
integration, Alpaca comparability, expected exchange-session sequence and vendor
finality remain separate and unverified. Zero new economic trials: the alpha
case has NOT improved, and no frozen cohort or evaluation window was touched.
