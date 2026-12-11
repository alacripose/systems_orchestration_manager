# The window check, inside the door, 2026-12-11

**Agent:** Buffy, an orchestrating civilian. Ala is the owner and is not in this chat.
**Task, relayed:** put the window check inside the write path before the signatures, prove it three
ways with the real frame, close limits 4 and 3 where the door can see, show the rest of the door
still works, and report plainly.

## 1. Where the check now runs

| What | File and line |
|---|---|
| the call, before the claim is built and before a key is read | `orchestration-devkit/src/main.rs:618`, in the `prove-write` arm |
| the rule | `orchestration-devkit/src/ratchet.rs:132`, `pub fn measure` |
| the door's own clock for a run | `orchestration-devkit/src/act.rs:757`, `pub fn run_with_timeout` |
| the door's state for a run result | `orchestration-devkit/src/ratchet.rs:308`, `pub fn observed_state` |

`prove-write` reads the content, loads the window (`probes/ratchet/window.json`, override
`--window`), builds the operation from the path and the bytes, and calls `ratchet::measure`. On a
refusal it prints the frame and exits 1. `envelope::sign`, `claim_for_write` and `write_with_proof`
are all after that line, so a refused write cannot be signed and cannot land. `write` and `replace`
still need a proof, and a proof can only come from `prove-write`, so the bypass is closed at the
one place a signature is made.

The frame carries `stage: "ratchet"`, the code, the field, the line it was measured against, the
register row with its digest, and `signatures: 0`.

## 2. The three proofs

### a. A write outside the window is refused, and nothing is signed

Path `C:/Users/ala/AppData/Local/Temp/ratchet-refusal.md` — the operating system temp folder, on the
drive that has no authoritative root.

```json
{
  "held": false,
  "stage": "ratchet",
  "path": "C:/Users/ala/AppData/Local/Temp/ratchet-refusal.md",
  "refusal": "window-path-outside",
  "field": "roots",
  "measured_against": "ticket T-RATCHET-0001 clause 17 item 5 (contract F:/Documents/civilians/contracts/development_contract.md line 364)",
  "register": {
    "path": "logs/authority/2026-12-08-work-in-a-temp-directory-on-c.jsonl",
    "digest": "blake3:18ac2d961b7e9a970699e73bcfc60b4c49d792f5a127ffc555670fa2ad6303fa",
    "rule": "no-temp-and-no-c"
  },
  "detail": "the path is the operating system temp folder",
  "signatures": 0
}
```

Exit 1. No `signature_a`, no `signature_b`, no envelope. No file at that path.

### b. The same content, inside the window, is signed and lands

Path `evidence/2026-12-11-ratchet-door-land.md`, content `a note that belongs inside the window`.

```json
"held": true,
"bytes": 38,
"digest": "blake3:d685e4d0e8d4e9b5e2bb38b891e371010aba907ad1e9e49439510cfe6efc45fc",
"envelope digest": "blake3:79b7a9e141c3bdc2fdc7eb7ebd3f9692888330d7fe4b5b5d24a484554eaf118d",
"signature_a": "b5dfbda15fb860eaf030a5206784a340353fac7467a1f88ecfeb27e1bd36329b...",
```

The full frame is `evidence/2026-12-11-ratchet-door-landed.json`. Exit 0.

### c. A re-implemented reader is refused at the door

The payload is a small reader that opens `freebuff-desktop/projects` — the same store the family's
archive reader opens. The operation does not declare a capability; the door resolved it from the
content.

```json
{
  "held": false,
  "stage": "ratchet",
  "path": "F:/Documents/systems_orchestration_manager/probes/build/archive_reader_door.rs",
  "refusal": "duplicate-implementation",
  "field": "capabilities",
  "measured_against": "ticket T-RATCHET-0001 clause 17 item 6 (contract F:/Documents/civilians/contracts/development_contract.md line 365)",
  "register": {
    "path": "logs/authority/2026-12-11-session-archive-owner-turns.jsonl",
    "digest": "blake3:61dfb1cd8ded2c8a80af0770851360f8af9366208d098f4642309f41acccc414",
    "rule": "one-reader-per-capability"
  },
  "detail": "capability \"session-archive-read\" is already provided by F:/Documents/systems_orchestration_manager/probes/session_archive/src/main.rs, and the content carries the marker [\"freebuff-desktop/projects\"]",
  "signatures": 0
}
```

Exit 1, and no file was written.

## 3. Limits 3 and 4, as far as the door can see

**Limit 4, a timeout.** `run` now takes `--timeout-ms`. The door starts the child, waits on its own
clock, kills it when the limit passes, and records the result itself:

```json
{
  "held": false,
  "state": "timed-out",
  "refusal": "run-timed-out",
  "detail": "git ran past 5ms and was stopped by the door",
  "milliseconds": 72
}
```

`ratchet::observed_state` reads `state` from that frame. An absence claim is accepted only when the
door's own record says `completed` and the resolver was used. A caller's `search_state` is not
enough: case 3, which declares `search_state: "timed-out"` and no door record, is refused with
`unresolved-absence`. That is why the door's selftest row count went from 5 of 7 refusing to 6 of 7.

**Limit 3, a capability resolved from the file.** The window now carries `markers` for each
capability, and `measure` matches a marker in the bytes the door is about to sign when no capability
is declared. Proof c above is exactly that: no declared name, refusal by content. This works where the door sees the bytes, which is every `prove-write`, and only for a source file:
a marker in a note or a frame means the note quotes the string, not that it reads the store. The
first run of this evidence proved the point — the door refused my own report for quoting the marker,
so marker matching is now limited to `.rs .ts .tsx .js .py .go .java .c .cpp .sh .ps1`.

It does not work for:
- a copy made by another program, which the door never sees;
- a reader written in a style that opens the same store without any marker string;
- an install from a path whose content is not read (an install op carries a source path, not bytes).

In those cases the name match stands, and the name match is what the register row can evidence.

## 4. The rest of the door still works

| Run | Before this change | After |
|---|---|---|
| `devkit-example selftest` | 170/182 held, 12 refused | 179/191 held, 12 refused |

Nine rows are new: the window row, the six refusals, the control, and the summary. All nine hold.
The 12 refusals are the same 12 that were refused before; none is new and none was weakened.

One ordinary signed write that passes is proof b: 38 bytes, dual signature, exit 0, at
`evidence/2026-12-11-ratchet-door-land.md`.

## 5. Remaining limits, plainly

1. **`replace` and `write` do not measure the window themselves.** They need a proof, and a proof
   comes from `prove-write`, which measures. If a proof is ever accepted from another source, the
   window check must move into `act::write_with_proof` as well.
2. **The window is still a file, not a ticket.** A caller renders the ticket into it.
3. **Two copies of the rule exist**: `orchestration-devkit/src/ratchet.rs` enforces, and
   `probes/ratchet` is the net that CI can build without the gpui link. Both read one window file,
   but the code is in two places, and that is a drift risk the CI job only partly covers (it diffs
   the window, not the rules).
4. **The resolver is not a door command yet.** The door can measure a run it performed, but there is
   no `resolver` verb, so an absence cannot yet be *proven* at the door; it can only be refused when
   the record is missing or unfinished.
5. **A reader in another extension is matched by name only.** A `.txt` or an extensionless script
   that opens the store, with no declared capability, is not caught.
6. **Installs are checked by name.** An install op carries a source path, not bytes, so marker
   matching does not reach it.

## 6. Evidence files

| File | What it is |
|---|---|
| `evidence/2026-12-11-ratchet-door-refused.json` | frame (a), the raw bytes |
| `evidence/2026-12-11-ratchet-door-landed.json` | frame (b), the raw bytes |
| `evidence/2026-12-11-ratchet-door-duplicate.json` | frame (c), the raw bytes |
| `evidence/2026-12-11-ratchet-door-timeout.json` | the door's own timed-out run |
| `evidence/2026-12-11-ratchet-door-selftest.txt` | the full selftest, 191 rows |
