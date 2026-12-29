#!/usr/bin/env bash
# Remove one literal from one named branch with git filter-branch.
# The literal is passed in HISTORY_REWRITE_LITERAL so it is not stored in this script.
set -euo pipefail

if [ "$#" -lt 4 ]; then
  echo "usage: history-rewrite.sh <repo> <branch> <replacement> <path>..." >&2
  exit 2
fi

repo="$1"
branch="$2"
replacement="$3"
shift 3

literal="${HISTORY_REWRITE_LITERAL:?HISTORY_REWRITE_LITERAL is required}"

# Escape the literal for a sed basic regular expression with | as the delimiter.
esc="$(printf '%s' "$literal" | sed \
  -e 's/[\\&|]/\\&/g' \
  -e 's/\./\\./g' \
  -e 's/\*/\\*/g' \
  -e 's/\[/\\[/g' \
  -e 's/\]/\\]/g' \
  -e 's/\^/\\^/g' \
  -e 's/\$/\\$/g')"
rep="$(printf '%s' "$replacement" | sed -e 's/[\\&|]/\\&/g')"

HISTORY_REWRITE_PATHS="$(printf '%s\n' "$@")"
export HISTORY_REWRITE_ESC="$esc"
export HISTORY_REWRITE_REP="$rep"
export HISTORY_REWRITE_PATHS

git -C "$repo" filter-branch -f --tree-filter '
if [ -n "${HISTORY_REWRITE_PATHS:-}" ]; then
  while IFS= read -r p; do
    [ -n "$p" ] || continue
    if [ -f "$p" ]; then
      sed -i "s|${HISTORY_REWRITE_ESC}|${HISTORY_REWRITE_REP}|g" "$p" || true
    fi
  done <<EOF_PATHS
${HISTORY_REWRITE_PATHS}
EOF_PATHS
fi
' -- "$branch"

git -C "$repo" update-ref -d "refs/original/refs/heads/$branch" >/dev/null 2>&1 || true
