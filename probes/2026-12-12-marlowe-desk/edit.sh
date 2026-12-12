#!/bin/bash
# The one edit that clears the 8742 fault at its cause, through the door's `replace` route.
#
# The find and replace pair lives in edit.json, so this script, the staging probe and the door all read one
# copy. A single contiguous replace means one claim and one proof cover the whole change: one thread per
# peer in the accept loop, a read timeout in `handle`, and a silent peer released by name.
# Run from the office root. Arguments: [--proof <envelope>]
set -u
D=./orchestration-devkit/target/release/devkit-example.exe
T="T-EMBER-0001 agents=blake3:ff9144c4b0adc28cc1aeed44eeca47f3533b143e346366d639c1502298a2b66a@systems_orchestration_manager"
P=F:/Documents/systems_orchestration_manager/orchestration-devkit/src/stream.rs
J=probes/2026-12-12-marlowe-desk/edit.json
FIND="$(node -p "require('./$J').find")"
REPL="$(node -p "require('./$J').replace")"
$D replace --path "$P" --ticket "$T" --find "$FIND" --replace "$REPL" "$@"
