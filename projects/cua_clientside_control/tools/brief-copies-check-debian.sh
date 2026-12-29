#!/bin/sh
# Debian caller for the one read-only brief-copies check.
# Usage: brief-copies-check-debian.sh <pushed-commit> [repo-root]
# The check reads the manifest and both repo copies from <pushed-commit>, never from stale disk copies.
set -eu
commit="${1:?usage: brief-copies-check-debian.sh <pushed-commit> [repo-root]}"
root="${2:-/mnt/f/Documents/systems_orchestration_manager}"
exec node "$root/projects/cua_clientside_control/tools/brief-copies-check.mjs" --scope debian --root "$root" --commit "$commit"
