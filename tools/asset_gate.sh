#!/usr/bin/env bash
# Narrow SWF asset gate.
# Targets: swf files; the copyrighted input tree extracted from swf-cell-runtime; images from that extraction.
# .vpk, .dll, .exe and every other game file the family ships stay allowed.
set -uo pipefail

is_image_ext() {
  case "${1,,}" in
    *.png|*.jpg|*.jpeg|*.gif|*.webp|*.bmp|*.tif|*.tiff|*.ico|*.svg|*.psd)
      return 0 ;;
  esac
  return 1
}

paths=()
if [ "$#" -gt 0 ]; then
  paths=("$@")
else
  if ! git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
    echo "asset-gate-refused: git-worktree-unreadable"
    exit 2
  fi
  while IFS= read -r -d '' item; do
    paths+=("$item")
  done < <(git ls-files -z)
fi

checked=0
refused=0
for raw in "${paths[@]}"; do
  path="${raw//\\//}"
  path="${path#./}"
  lower="${path,,}"
  checked=$((checked + 1))
  hit=0
  if [[ "$lower" == *.swf ]]; then
    echo "asset-gate-refused: swf-file $path"
    hit=1
  fi
  if [[ "$path" == "projects/swf-cell-runtime/input" || "$path" == projects/swf-cell-runtime/input/* ]]; then
    if is_image_ext "$path"; then
      echo "asset-gate-refused: swf-extraction-image $path"
    else
      echo "asset-gate-refused: swf-extraction-input $path"
    fi
    hit=1
  fi
  if [ "$hit" -eq 1 ]; then
    refused=$((refused + 1))
  fi
done

if [ "$refused" -gt 0 ]; then
  echo "asset-gate-held: false checked=$checked refused=$refused"
  exit 1
fi
echo "asset-gate-held: true checked=$checked refused=0"
exit 0
