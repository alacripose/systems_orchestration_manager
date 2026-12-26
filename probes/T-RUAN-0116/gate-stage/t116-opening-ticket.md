# T-RUAN-0116: grow the door read arm and read the desktop lock evidence

Buffy accepted the desktop lock trace at the recorded head. This ticket grows the door read arm for this project only.

## Branch and scope

| Item | Value |
| --- | --- |
| Branch | `ruan/t-ruan-0057-llvm-install` |

- Declare `wevtutil.exe`, `reg.exe`, and `powercfg.exe` in the project scope with measured digests.
- Refuse the named write verbs for those programs and prove each refusal.
- Read the desktop lock evidence through the new door programs.

## Constraints

Each declared program runs only under a ticket. A refusal answers with its own refusal name and no body.
