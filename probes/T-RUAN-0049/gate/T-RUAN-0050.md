# T-RUAN-0050 server stop route

## One: gap

The T49 desk test hit `unknown option --stop` on the `server` route.
The T49 worktree door offers only `server --start`.
The desk server kept listening on the loopback and TLS ports until I stopped its process by PID.

## Two: clean stop

A clean stop needs a signed `server --stop <name> --ticket <id> --proof <envelope>` route.
The proof claim is `server-stop|<name>|<ticket>`.
The route reads the server state file.

The route stops the recorded PID.

The route removes the state file.
The route confirms the loopback and TLS ports close.

A refused stop returns `server-stop-refused` and names the live state.

## Three: acceptance

| Check | Expected result |
| --- | --- |
| Stop claim | A signed stop proof holds for the named ticket. |
| Process stop | The recorded desk PID exits. |
| State file | The route removes the state file. |
| Port check | Loopback and TLS ports close. |
| Refusal | A bad proof returns `server-stop-refused` with the live state. |

## Four: landing

Family prose writers run on every prose string. The pinned gate runs through a foreground door stream with its log inside `lives/ruan/`.

Commit as `Ruan <ruan@family>`, push the branch, and keep the PR open for Ala.
