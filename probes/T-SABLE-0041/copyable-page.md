# One route to run the pinned gate from the stream

Copy these steps into a brief.

## Exact command

Start a door stream from the office root:

```
F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe stream 8751 60000
```

Call the registered runner by name:

```
node F:/Documents/systems_orchestration_manager/lives/sable/digest-chain-followup/probes/T-SABLE-0041/stream_call_registered.mjs 8751 stream-gate-runner.exe "<ticket suffix>" -- gate --floor 1 <path...>
```

Use a free port and the ticket suffix for the work. The proof table lists the two proved ports.

| Item | Value |
|---|---|
| Proof ticket | `T-SABLE-0041` |
| Proved port | `8751` |
| Proved port | `8752` |

## Flags

| Flag | Meaning |
|---|---|
| `stream <port> <ttl-ms>` | starts the door stream on `127.0.0.1`. T-SABLE-0041 used `60000` ms. |
| `<port>` | stream port in the client command. |
| `<program-name>` | registered runner name `stream-gate-runner.exe`. The door resolves the registered absolute path `F:/Documents/systems_orchestration_manager/lives/sable/build/stream-gate-runner.exe`. |
| `<ticket suffix>` | ticket id with `@systems_orchestration_manager`. |
| `--` | end of client options. The words after it go to the runner. |
| `gate` | gate mode. |
| `--floor N` | minimum prose strings the gate must see. Default is 1. The gate passes only with 0 findings, at least N strings and no unreadable file. |
| `<path...>` | one or more files to gate. |
| `rewrite <path>` | rewrite mode. It changes only protected code spans and blocks. It prints changed, before, after, gate digest and pin. |

## Refusal table

| Code or answer | Meaning | What to do |
|---|---|---|
| `python-execution-surface-refused` | A caller handed a Python path or program to the door. | Call the registered runner, never a `.py` file. |
| `run-script-program-refused` | The door does not admit the name or the bytes. | Call the registered absolute path `F:/Documents/systems_orchestration_manager/lives/sable/build/stream-gate-runner.exe`. |
| `program-row-absent` | The table the door reads has no row for that name and project. | Add the row in the table the live door reads, or call the absolute path. |
| `program-digest-mismatch` | Binary bytes moved from the row digest. | Do not trust it. Restore the bytes or refresh the row with a signed proof. |
| `run-failed` or exit 1 | The gate refused the list. | Read the gate JSON in stdout. Fix findings, floor or unreadable paths. Do not route around the gate. |
| `prose-pin-mismatch` | Embedded gate bytes do not match the pin. | Rebuild from the pinned package. |
| `read-failed` | A file is missing or unreadable. | Check the path. |

## When the door refuses the program name

If the door refuses `stream-gate-runner.exe` with `run-script-program-refused`, call the absolute path. The path is `F:/Documents/systems_orchestration_manager/lives/sable/build/stream-gate-runner.exe`. The row digest must stay `blake3:acbcd79e0f74052e7c19bdc9f97db80532aa8ba1dfa0664aa7f52f5cb5e85773`.
