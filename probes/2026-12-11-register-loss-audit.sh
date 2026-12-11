#!/usr/bin/env bash
# 2026-12-11 register loss audit.
#
# Reads the rollout's own per-file table (evidence/2026-12-11-fixture-rollout.tsv), and for each
# declared root compares the current AGENTS.md with the file as it stood before the fixture
# rollout at 03:02 on 2026-12-11:
#
#   git repo, rollout commit found  -> baseline is that commit's parent
#   git repo, no rollout commit     -> baseline is HEAD (the write left a dirty tree)
#   no git history                  -> the row is reported as unmeasurable, not as zero loss
#
# A line is "missing" when it existed in the baseline more times than it exists now. Blank lines
# are not counted. Non-blank order is kept, so each missing line carries its old line number.
#
# Writes evidence/2026-12-11-register-loss/<name>.missing.tsv and one summary row per project.
set -u

cd "$(dirname "$0")/.." || exit 2
TABLE=evidence/2026-12-11-fixture-rollout.tsv
OUT=evidence/2026-12-11-register-loss
TMP=$OUT/.tmp
rm -rf "$TMP"
mkdir -p "$TMP"

SUMMARY=$OUT/summary.tsv
printf 'project\troot\tbaseline\told_lines\tnow_lines\tmissing_lines\tmissing_in_block\tmissing_after_block\tstatus\n' > "$SUMMARY"

# The registered block of the day before the header injection: office AGENTS.md at e6f8b5b^.
# A root with no git history is measured against these lines, because the fixture was one block
# carried by every register, and this is the block each of them carried at 03:02 on 2026-12-11.
OLD_BLOCK=$TMP/old-block.md
git show e6f8b5b^:AGENTS.md > "$TMP/old-office.md" 2>/dev/null || : > "$TMP/old-office.md"
awk '/\*\*family-permanent-fixture:begin\*\*/{f=1} f{print} /\*\*family-permanent-fixture:end\*\*/{if(f) exit}' \
  "$TMP/old-office.md" > "$OLD_BLOCK"
BLOCK_LINES=$(wc -l < "$OLD_BLOCK" | tr -d ' ')

if [ ! -f "$TABLE" ]; then
  echo "rollout-table-absent: $TABLE" >&2
  exit 2
fi

count=0
while IFS=$'\t' read -r name state before how after root; do
  [ -z "${root:-}" ] && continue
  count=$((count + 1))
  file="$root/AGENTS.md"
  missingfile="$OUT/$name.missing.tsv"
  printf 'old_line\toccurrences\ttext\n' > "$missingfile"

  if [ ! -f "$file" ]; then
    printf '%s\t%s\t%s\t-\t-\t-\tregister-absent\n' "$name" "$root" "-" >> "$SUMMARY"
    continue
  fi

  now_lines=$(wc -l < "$file" | tr -d ' ')

  if ! git -C "$root" rev-parse --is-inside-work-tree >/dev/null 2>&1; then
    awk 'NR==FNR { if ($0 != "") { if (!($0 in first)) { first[$0]=FNR; order[++n]=$0 } seen[$0]++ } next }
         { if ($0 != "" && ($0 in seen) && seen[$0] > 0) seen[$0]-- }
         END { for (i=1;i<=n;i++) { l=order[i]; if (seen[l] > 0) printf "%d\t%d\t%s\n", first[l], seen[l], l } }' \
      "$OLD_BLOCK" "$file" >> "$missingfile"
    missing=$(($(wc -l < "$missingfile") - 1))
    printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\tno-git-history\n' \
      "$name" "$root" "pre-injection-block-$BLOCK_LINES-lines" "$BLOCK_LINES" "$now_lines" "$missing" "$missing" 0 >> "$SUMMARY"
    continue
  fi

  if [ "$(git -C "$root" rev-parse --show-toplevel 2>/dev/null)" != "$(cd "$root" && pwd)" ] &&
     [ "$(git -C "$root" rev-parse --show-toplevel 2>/dev/null)" != "$(cd "$root" && pwd -W 2>/dev/null)" ]; then
    printf '%s\t%s\t%s\t-\t%s\t-\t-\t-\tnested-checkout\n' "$name" "$root" "outer-repo" "$now_lines" >> "$SUMMARY"
    continue
  fi

  if ! git -C "$root" ls-files --error-unmatch AGENTS.md >/dev/null 2>&1; then
    printf '%s\t%s\t%s\t%s\t%s\t-\t-\t-\tregister-untracked\n' "$name" "$root" "HEAD" "-" "$now_lines" >> "$SUMMARY"
    continue
  fi

  rollout=$(git -C "$root" log --format='%H %ci %s' -40 -- AGENTS.md 2>/dev/null |
    awk 'tolower($0) ~ /fixture rollout|permanent fixture block/ && $2 ~ /^2026-12-11/ {print $1; exit}')
  if [ -n "$rollout" ]; then
    base="$rollout^"
    baseline="parent-of-${rollout:0:7}"
  else
    base=HEAD
    baseline="HEAD-$(git -C "$root" rev-parse --short HEAD 2>/dev/null)"
  fi

  if ! git -C "$root" show "$base:AGENTS.md" > "$TMP/$name.old" 2>/dev/null; then
    printf '%s\t%s\t%s\t%s\t%s\t-\t-\t-\tbaseline-unreadable\n' "$name" "$root" "$baseline" "-" "$now_lines" >> "$SUMMARY"
    continue
  fi

  old_lines=$(git -C "$root" show "$base:AGENTS.md" | wc -l | tr -d ' ')

  awk 'NR==FNR { if ($0 != "") { if (!($0 in first)) { first[$0]=FNR; order[++n]=$0 } seen[$0]++ } next }
       { if ($0 != "" && ($0 in seen) && seen[$0] > 0) seen[$0]-- }
       END { for (i=1;i<=n;i++) { l=order[i]; if (seen[l] > 0) printf "%d\t%d\t%s\n", first[l], seen[l], l } }' \
    "$TMP/$name.old" "$file" >> "$missingfile"

  missing=$(($(wc -l < "$missingfile") - 1))
  block_end=$(awk '/\*\*family-permanent-fixture:end\*\*/{print FNR; exit}' "$TMP/$name.old")
  if [ -z "${block_end:-}" ]; then block_end=0; fi
  in_block=$(awk -F'\t' -v e="$block_end" 'NR>1 && $1+0 <= e+0' "$missingfile" | wc -l | tr -d ' ')
  after_block=$(awk -F'\t' -v e="$block_end" 'NR>1 && $1+0 > e+0' "$missingfile" | wc -l | tr -d ' ')

  dirty=""
  if ! git -C "$root" diff --quiet -- AGENTS.md 2>/dev/null; then dirty="dirty-worktree"; fi
  if ! git -C "$root" diff --cached --quiet -- AGENTS.md 2>/dev/null; then dirty="${dirty:+$dirty,}staged-change"; fi

  printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' "$name" "$root" "$baseline" "$old_lines" "$now_lines" "$missing" "$in_block" "$after_block" "${dirty:-clean}" >> "$SUMMARY"
done < "$TABLE"

rm -rf "$TMP"
echo "rows: $count"
awk -F'\t' 'NR>1 { print $6 }' "$SUMMARY" | sort | uniq -c | sort -rn | head -20
awk -F'\t' 'NR>1 && $6 ~ /^[0-9]+$/ && $6 > 0 { total += $6; block += $7; after += $8 }
     END { printf "missing-lines-total: %d\nmissing-in-block: %d\nmissing-after-block: %d\n", total, block, after }' "$SUMMARY"
