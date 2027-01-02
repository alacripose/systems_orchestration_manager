#!/usr/bin/env bash
set -e
cd /f/Documents/systems_orchestration_manager
export MSYS2_ARG_CONV_EXCL='*'
export MSYS_NO_PATHCONV=1
D=orchestration-devkit/target/release/devkit-example.exe
OUT=probes/T-BUFFY-0128
TOKEN='T-BUFFY-0128 agents=blake3:f826c7bdd7dc62a729882f72084487525531949ea9654bd33597342d043b62e6@systems_orchestration_manager'
NAME="$1"; shift
PROGRAM="$1"; shift
CLAIM="debian-run|192.168.0.15|$PROGRAM"
ARGS=()
for a in "$@"; do
  CLAIM="$CLAIM $a"
  ARGS+=(--arg "$a")
done
CLAIM="$CLAIM|$TOKEN"
printf '%s' "$CLAIM" > "$OUT/claims/$NAME.claim"
"$D" envelope sign "$OUT/claims/$NAME.claim" keys/release-a.key keys/release-b.key > "$OUT/claims/$NAME.proof.json"
DEVKIT_ROOT='F:/Documents/systems_orchestration_manager' "$D" debian-run --program "$PROGRAM" "${ARGS[@]}" --ticket "$TOKEN" --proof "$OUT/claims/$NAME.proof.json" > "$OUT/evidence/$NAME.json"
