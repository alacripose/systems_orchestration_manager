# 2026-12-01: the Axis bridge names a key that does not exist, and the bridge cannot reach the Axis

**Measured, not inferred.** Receipt: `probes/axis-live.json`.

## What is true now

| Fact | Value | How I measured it |
|---|---|---|
| configured host | `192.168.0.15` | `hosts.debian_host()` → `runlogs/toast/debian-host.txt` |
| configured user | `alacrity` | `hosts.debian_user()` → `runlogs/toast/debian-user.txt` |
| host ssh port | open | TCP connect on port 22 |
| client tunnel `127.0.0.1:18777` | timeout | TCP connect |
| ssh key `m0/id_ed25519` | not at that path | `ssh -i m0/id_ed25519` → "Identity file not accessible" |
| ssh private keys found | none in the two places I searched | this checkout and `%USERPROFILE%\.ssh` |
| Axis answer | none | `probes/axis_live.py` verdict `host-reached-loop-down` |

**RETRACTED, mine:** I wrote "no SSH private key exists anywhere on this machine". That is not what I measured.

I searched this checkout and `%USERPROFILE%\.ssh` and found nothing. Then I generalised to the whole machine.

A key can live under the WSL side, another profile, an agent directory or a mounted path. I did not look in those places.

The table holds the honest statement: no key exists at the path the bridge names. I also found no key in the two directories I searched.

## What this corrects

Earlier in this session I reported the Axis as "live and reachable". I based that claim on one call that returned a real `popit.axis-bridge/1` row.

That call succeeded because a tunnel was briefly up. Every call after it refused with `axis-unreachable`.

Reporting the successful one as the state of the transport was wrong. **One answer is not a transport.** The transport carries the claim about the Axis.

**Also retracted:** I wrote "the Debian loop was never reachable from this session". One call did succeed, so the loop was reachable at least once. It does not answer now, and nothing in this checkout opens the tunnel.

The stale facts, named:

1. `KEY = "m0/id_ed25519"` in `axis_bridge.py` names a path with no file at it. The bridge cannot open its own tunnel from that path. So `ensure()` depends on something else holding one open.
2. The tunnel starts out of band. One successful call proves one existed. Nothing in this checkout creates it.

The Axis depends on a step that is not in the repository. That step is the same class of defect as the temp trust root. The mechanism works, but its credential is ephemeral.

3. The host answers on its ssh port. The machine is up. This is not a network problem.
4. The right way to serve the Axis from here does not use an SSH key. The family's own carrier is the Freebuff desktop app and the civilian dial-in desk. Prompt Buffy through that app or work a civilian task, instead of hand-rolling an SSH transport.

Do not report a missing hand-rolled SSH transport as a finding about the machine.

## What this means for every Axis-backed claim

A civilian answer, a sweep, a probe or an audit must carry its transport. That transport supports any claim that the Axis answered.

The family already has the refusal for this: `axis-unreachable`. The honest response reports that refusal instead of one successful sample.

## The fix, in order

1. Materialise the key the bridge names, or point `KEY` at a key that exists. Record which key the bridge uses.
2. Make `ensure()` open the tunnel from the checkout, so the bridge is self-sufficient.
3. Add the transport to every Axis-bearing receipt. Then a reader can tell a live answer from a remembered one.

None of the three steps has run yet.
This file exists so the next session starts from the measurement instead of my earlier overstatement.
