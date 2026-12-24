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

## Five: pending marker removal path

The T49 door refused `remove` for `orchestration-devkit/devkit-marker.json.pending` with `receipt-not-this-delete`.
The file stays in place as recorded in the T49 pending remove refusal log.

The remove proof claim must be one exact string:

`remove|<absolute canonical path>|<blake3 digest of the bytes>|<ticket>`

The path is the path the door builds from `--path`.
The door shows that path in its refusal.

On this Windows host the path is absolute and uses backslashes.
For the pending file that path is `F:Documentssystems_orchestration_managerorchestration-devkitdevkit-marker.json.pending`.

The digest is `blake3:410c22e11acdf0653a2df64a970443448e2ed46b635fd42405c6f2882b39315f` for the current bytes.
The ticket must be the exact ticket string passed to `remove`.

The proof is a dual-signed envelope over that exact claim.
Two distinct keys must sign it.

`receipt-not-this-delete` fires before any delete.
The signed claim did not equal the claim the door built at the remove proof check.

The earlier claim used a relative path.
Its string did not match the full canonical path the door compared.

A later solve should read the path the door reports.
It should digest the bytes the door reports.
It should sign that exact claim.

It should pass the ticket unchanged.

A relative path gives the same refusal.
A forward-slash path gives the same refusal.

A digest from other bytes gives the same refusal.
The route also returns `rename-source-untracked` for a rename of this untracked file.
