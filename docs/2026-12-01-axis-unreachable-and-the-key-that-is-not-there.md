# 2026-12-01 — the Axis bridge is configured but unreachable, and the key it names does not exist

**Measured, not inferred.** Receipt: `probes/axis-live.json`.

## What is true now

| Fact | Value | How it was established |
|---|---|---|
| configured host | `192.168.0.15` | `hosts.debian_host()` → `runlogs/toast/debian-host.txt` |
| configured user | `alacrity` | `hosts.debian_user()` → `runlogs/toast/debian-user.txt` |
| host ssh port | **open** | TCP connect on 22 |
| client tunnel `127.0.0.1:18777` | **timeout** | TCP connect |
| ssh key `m0/id_ed25519` | **does not exist** | `ssh -i m0/id_ed25519` → "Identity file not accessible" |
| any ssh private key on this machine | **none found** | search of the checkout and `%USERPROFILE%\.ssh` |
| Axis answer | **none** | `probes/axis_live.py` verdict `host-reached-loop-down` |

## What this corrects

Earlier in this session I reported the Axis as "live and reachable" on the strength of one
call that returned a real `popit.axis-bridge/1` row. That call succeeded because a tunnel was
briefly up. Every call after it refused with `axis-unreachable`. Reporting the successful one
as the state of the transport was wrong: **one answer is not a transport, and the transport is
what a claim about the Axis rests on.**

The stale facts, named:

1. **`KEY = "m0/id_ed25519"` in `axis_bridge.py` names a file that is not on disk.** The bridge
   cannot open its own tunnel, so `ensure()` can never succeed unless something else already
   holds one open.
2. **The tunnel is established out of band.** The successful call proves one existed; nothing
   in this checkout creates it. So the Axis depends on a step that is not in the repository,
   which is the same class of defect as the temp trust root: the mechanism is correct and its
   credential is ephemeral.
3. **The host is reachable and its ssh port is open.** The machine is up. This is not a network
   problem, it is a credential problem.

## What this means for every Axis-backed claim

A civilian answer, a sweep, a probe or an audit that says the Axis answered cannot be trusted
unless it carries the transport that carried it. The family already has the refusal for this —
`axis-unreachable` — and the honest thing is to report it rather than to report the one
successful sample.

## The fix, in order

1. Materialise the key the bridge names, or point `KEY` at a key that exists, and record which.
2. Make `ensure()` open the tunnel from the checkout, so the bridge is self-sufficient.
3. Add the transport to every Axis-bearing receipt, so a reader can tell a live answer from a
   remembered one.

None of the three is done. This file exists so the next session starts from the measurement
instead of from my earlier overstatement.
