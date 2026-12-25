# FINDING-395 publication verification

Foreground `make check-all` completed with exit 0 before commit. Backend lint,
format and strict typing passed; 19,470 backend tests passed (67 warnings), with
coverage above the unchanged 85% gate. Frontend lint/types and 784 tests across
66 files passed; coverage was 97.9% statements and 98.57% lines.

The first sandboxed gate attempt refused access to the existing uv cache before
lint; the authorized full invocation above completed. No test, threshold or
production code changed. Verification was never left running unattended.

Local full gate log: `/tmp/qf-w52-s3-check-all.log`.
SHA256: 07c12abdc3f771238c3cf407a9f12ad822ba178fdb4cd7743c5e15ddfd4c4782.

The independent final review binds the scientific evidence file hashes. Exact
post-push CI belongs in the local session ledger because its commit does not exist
until this evidence is committed. No hosted workflow was dispatched manually.
