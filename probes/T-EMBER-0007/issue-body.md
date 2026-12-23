# One prose runner for a ticket file list

| Field | Value |
| --- | --- |
| Ticket | `T-EMBER-0007` |
| Green check | Accepted prior piece `T-EMBER-0006` |
| Runner | `probes/T-EMBER-0007/prose_runner.py` |

## Goal

Every civilian needs a simple way to run the writer and the pinned gate. The runner takes a ticket id and a file list. The runner runs through the devkit `script` route.

## Proof

The runner proves one passing list and one refusing list. It prints state, findings, files walked, prose strings read, floor, gate digest, pin and head at run time. It writes one JSON result beside the ticket.

## Safety

One receipt belongs to one run. The runner refuses a reused receipt path. The claim carries every file path and digest.

The runner refuses a moved digest and prints every failed field.
