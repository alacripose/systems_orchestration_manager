# T-RUAN-0053 record

## What changed

The `write` and `prove-write` routes gain an optional `--if-digest` flag. A shared roster path now requires that digest.

A missing digest returns `write-if-digest-required`. A stale digest returns `write-digest-changed` with both values.

The file stays unchanged on a refusal. A private file needs no digest.

## Real checks

The shared scratch roster refused a missing digest and a stale digest. A matching digest wrote the new row.

The office roster digest matched before and after the checks. The gate passed with zero findings on the ticket.
