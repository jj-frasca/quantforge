#!/usr/bin/env bash
# ADR-451: daily launchd runner for ADR-449 custody. No credentials, no pull/rebase/stash.
# ADR-462: a rejected push is retried from a throwaway worktree, never from the shared tree.
set -uo pipefail
export PATH="$HOME/.local/bin:/usr/local/bin:/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin"

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
RECEIPTS="docs/evidence/ADR-448/custody"
publish_receipts_only() {
  local scratch commit status=1
  git fetch -q origin master 2>&1 | tail -n 2 || { echo "fetch failed (retry next run)"; return 1; }
  scratch="$(mktemp -d)"
  if git worktree add -q --detach "$scratch/tree" origin/master; then
    status=0
    # `git cherry` marks commits already published under another SHA with "-".
    for commit in $(git cherry origin/master HEAD | sed -n 's/^+ //p'); do
      # Only commits made of receipts and nothing else: a peer's unpushed work stays unpushed.
      [[ -n "$(git diff-tree --no-commit-id --name-only -r "$commit" -- "$RECEIPTS")" ]] || continue
      [[ -z "$(git diff-tree --no-commit-id --name-only -r "$commit" -- . ":(exclude)$RECEIPTS")" ]] || continue
      git -C "$scratch/tree" cherry-pick "$commit" >/dev/null 2>&1 || { status=1; break; }
    done
    if [[ $status -eq 0 && "$(git -C "$scratch/tree" rev-parse HEAD)" != "$(git rev-parse origin/master)" ]]; then
      git -C "$scratch/tree" push -q origin HEAD:master 2>&1 | tail -n 2 || status=1
    fi
    git worktree remove --force "$scratch/tree"
  fi
  rm -rf "$scratch"
  if [[ $status -eq 0 ]]; then
    echo "receipts published from origin/master"
  else
    echo "receipt publish failed (retry next run)"
  fi
  return $status
}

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
  if git push -q 2>&1 | tail -n 2; then
    echo "pushed"
  else
    publish_receipts_only
  fi
fi
