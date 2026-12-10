# CI portability repair after publication

Exact master CI48513386753 on a307b6b18 reported18858passes and two failures:
the default shallow checkout lacks the original12073aeb input tree needed by the
identity-only protected-cohort check, and the Linux timezone database lacks the
backward US/Eastern alias used to construct one test fixture. No financial
threshold, source validation, assertion or test is removed or weakened.

The backend workflow now fetches only that one immutable historical revision
with depth1. A local bare shallow repository reproduces the missing object; the
bounded fetch restores the exact original input SHA256 (retained proof). No
whole-history fetch or provider request is needed. The alias fixture uses the
already-locked yfinance dependency pytz's explicit US/Eastern object. It still
checks native05/04UTC conversion, without requiring OS backward-zone links.
A canonical-only PYTHONTZPATH reproduces the original alias RED then passes
both targeted tests after the fix. Exact raw logs are losslessly compressed.

This changes CI prerequisites and test construction only. Production pilot code,
pre-target reviewed snapshots, original source/terminal records, archive hashes,
cohorts and trial accounting remain unchanged. No actual source/scorer/account
replay occurs, and no new experiment is adopted. Original pre-target reusable
code/fixture hashes and the ADR454 knowledge quarantine remain binding.
