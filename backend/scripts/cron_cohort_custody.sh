#!/usr/bin/env bash
# ADR-451: daily launchd runner for ADR-449 custody. No credentials, no pull/rebase/stash.
set -uo pipefail
export PATH="$HOME/.local/bin:/usr/local/bin:/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin"

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
RECEIPTS="docs/evidence/ADR-448/custody"
echo "== $(date -u +%Y-%m-%dT%H:%M:%SZ) custody runner"

cd "$REPO/backend" || exit 1
PYTHONPATH=. uv run python scripts/run_cohort_custody.py 2>&1 | tail -n 3

cd "$REPO" || exit 1
git ls-files --others --exclude-standard -- "$RECEIPTS" | grep '\.json$' | while IFS= read -r receipt; do
  msg="$(mktemp)"
  printf 'docs(evidence): ADR-449 custody receipt %s\n\nCommitted by the ADR-451 launchd runner; totals only.\n' "$receipt" > "$msg"
  if git add -- "$receipt" && git commit -q -F "$msg" -- "$receipt"; then
    echo "committed $receipt"
  else
    echo "commit failed for $receipt (retry next run)"
  fi
  rm -f "$msg"
done
if [[ -n "$(git log origin/master..HEAD --oneline -- "$RECEIPTS" 2>/dev/null)" ]]; then
  git push -q 2>&1 | tail -n 2 || true
  echo "push attempted"
fi
