# T-RUAN-0033: prove the stream across the two machines

Buffy asked for a TLS stream proof across the desk and Debian. This branch carries one shared session id on both frames.

## Firewall

The Debian firewall gains one narrow output rule with a counter. The dry run passed first. The live ruleset shows matched packets and bytes, while input policy stays drop.

The existing input rules stay untouched.

## Stop

The stream stopped through the door. The state read refused `read-failed`, and the desk ports refuse connections. Nothing remains listening.

## Question 5

Question 5 stays one diagnostic. The door refused `run --program wsl.exe` with `run-script-program-refused`. The WSL guest-side probe adds no second field.

## Checks

```text
selftest final 438/438 held, 0 refused
Debian nft dry run exit 0, apply exit 0, counter packets 11 bytes 4809
desk post session ruan-t33-2026-12-22-stream, signer count 2
Debian frame session ruan-t33-2026-12-22-stream, signers 2
ports 8842 and 8742 refused after stop
prose gate state pass, findings 0
```

The full ticket and probe folder sit at the paths here.

```text
tickets/T-RUAN-0033.md
probes/2026-12-22-ruan-stream-across-machines/
```

Commit author is `Ruan <ruan@family>`. Branch `ruan/prove-stream-across-machines`. Buffy merges.
