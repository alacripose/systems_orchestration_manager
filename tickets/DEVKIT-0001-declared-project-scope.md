# DEVKIT-0001: the devkit can carry a family project, and the gate agrees with the door

Status: open. The owner corrected this on December 7, and the standing request stands. That request asks the devkit to serve more family projects.

Project: `orchestration-devkit` in the office.

## Two defects, both measured in the live binary

### 1. `judge` permits what `write_file` refuses

### Measured one session, ticket `T-CLASSIC-LANDING-0001`

```
judge      candidate F:/Documents/deadlock-classic/site/landing-standards.json
           held: a typed act with a ticket and no interpolating construct

write_file path      F:/Documents/deadlock-classic/site/landing-standards.json
           scope-out: ... is outside the office root
```

The gate answers held and the door then refuses. That is the shape that made an unauthorised act
look sanctioned to this session. A gate that permits what the boundary forbids is not a gate.

The patch is small and belongs in `src/mcp.rs` `judge`, before the final `match`. When a candidate is non-empty and `crate::act::inside(candidate, ticket)` returns an error, refuse with that error. Then `judge` and `write_file` answer the same thing about the same path.

The call site passes the ticket, because §3 makes it mandatory. `act.rs` stays unclaimed. `mcp.rs` belongs to lattice, so the COORDINATION claim and handoff rows come first.

### 2. The generated AGENTS file refuses its own prose budget

Measured on `initialize`:

```
refused agents-file prose-refused: sentence-budget: a sentence in paragraph 2 has 20 words
```

`agents.rs` composes four facts at 18 words each, but the fixture splice line exceeds its own budget. So the gate generates no file at all, which confirms HANDOFF item 1 against the binary. The live session therefore runs with no generated register.

Fix: split the splice sentence, or exclude the splice from the checked section. Add a selftest row that fails when the generated body exceeds the budget. That row matters more than the fix, because this defect is a check disagreeing with its own producer.

## 3. The capability the office needs: a declared project scope

The office exists to orchestrate family projects. Each project lives outside `act::OFFICE`, so `write_file`, `read_file`, `list_dir` and `search` refuse it with `scope-out`. Project work went around that boundary through the editor or `run_script`, which the owner recorded as a collision.

A ticket cannot widen `inside`. A declaration can.

### Design

New file `orchestration-devkit/scope/projects.json`, inside the office, read at startup:

```json
{
  "schema": "popit.devkit-scope/1",
  "projects": {
    "deadlock-classic": { "root": "F:/Documents/deadlock-classic" },
    "deadlock-model-forge": { "root": "C:/Users/ala/Documents/deadlock-model-forge" }
  }
}
```

`inside` gains one argument, the ticket, and four rules:

1. A ticket carrying `@name` refuses `project-not-declared` when `name` is not in the file. This
   rule runs first, so the refusal is reachable whether or not the path is inside the office.
2. The office admits a path under `OFFICE`, as today.
3. The office admits a path under a declared root only when the ticket carries that project name. The form is `T-...@deadlock-classic`.
4. Everything else is `scope-out`, unchanged.

New refusals, each with a selftest row that must fire:

| refusal | when |
|---|---|
| `project-not-declared` | a ticket names a project the scope file does not hold |
| `ticket-does-not-name-the-project` | the path is under a declared root and the ticket names another project or none |
| `project-root-unreadable` | a declared root does not exist on this host |
| `scope-file-invalid` | the declaration is not the schema above |

What this does not do. It adds no second boundary language, flag or `--allow` escape. It never lets a ticket name a root outside the declaration.

It does not change the prose check. The owner can read the declaration file. No ticket can reach a root that is not in it.

### Why the ticket carries the project

The ticket already authorises the act. Naming the project on the ticket keeps one authorisation object rather than two. It also makes a cross-project act say so in its own text.

## 4. `run_script` is the open door, and it already reaches every sibling

Measured in the live binary on December 7:

```
run_script sha256sum F:/Documents/deadlock-classic/site/landing.json   held, digest returned
run_script git -C F:/Documents/deadlock-classic status --porcelain    held, sibling status returned
```

`act::run` takes a program and arguments and never calls `inside`. The four path acts refuse a sibling while a program reaches it.

The collision record measured its digests through that door. A scope for four tools beside an open door is no boundary.

### Design

`run` gains the ticket, and refuses by name:

| refusal | when |
|---|---|
| `run-script-cwd-outside-office` | the working directory resolves outside the office and not under a declared root |
| `run-script-program-outside-office` | the program resolves outside the office and not under a declared root |
| `run-script-arg-outside-office` | an argument resolves outside the office and the ticket does not name that project |

| `run-script-program-refused` | the program is neither an inspector (`git`, `sha256sum`, `where`), nor `cl`, nor an office build artifact |
| `run-script-subcommand-refused` | the git subcommand can write, such as `commit`, `push`, `checkout` or `reset` |

The kit resolves the program, its working directory and every argument fragment before the rule runs. It runs inspectors, `cl` and office build artifacts, so a launcher can carry a path inside the office. The kit judges a `..` segment, symlink or junction by where it lands, not by spelling.

The kit refuses a path escape before the argument rule, so one condition has one code. A bare name such as `sha256sum` or `git` resolves on PATH and stays permitted. The ticket rule is the one the path acts use.

A ticketed read of a sibling is an act, not a bypass. The cwd defaults to the office, and the kit refuses an interpreter or transport by name. A path check cannot see a path carried inside its own text.

Any argument or directory under a declared root needs `T-...@project`.

What this does not do. It does not parse program file access, so a program opening an unlisted path escapes this check.

It also leaves git subcommands alone, so a `git commit` write stays outside this path act. The record states this limit rather than implying a sandbox.

### The claim and handoff rows, as COORDINATION.md requires

`src/act.rs` stays unclaimed. `src/mcp.rs` belongs to lattice, and the tool schemas do not change under this design. Claim the judge patch above in `evidence/claims.json`, then append the handoff row before either edit lands.

## Shipped, 2026-12-07

`src/act.rs` and one hunk of `src/mcp.rs` carry this design. `cargo build --release` is clean, and the selftest holds 141/141 with fifteen new rows.

The kit also runs cl and built artifacts, hashes with BLAKE3, signs envelopes and writes records. The compiler temporary directory is the office, never the system drive.

The door proof:

| Check | Result |
|---|---|
| Read `deadlock-classic/AGENTS.md` without `@deadlock-classic` | The door refuses with `ticket-does-not-name-the-project` |
| Read with the project | The door returns 31194 bytes |
| `git -C F:/Documents/deadlock-classic rev-parse --short HEAD` without the project | The door refuses with `run-script-arg-outside-office` |
| The same git command with the project | The program returns `4e9b3bb` |
| Evidence | `evidence/selftest-boundary-2026-12-07.txt`, `evidence/door-proof-2026-12-07.jsonl`, and the handoff row of the same date |

The judge now refuses the same sibling path that `write_file` refuses.

## Acceptance

- `judge` refuses a candidate outside every declared root with `scope-out`, the same answer
  `write_file` gives.
- A declared root with a matching ticket performs a write that returns the BLAKE3 digest.
- The door refuses a declared root when the ticket names another project, with `ticket-does-not-name-the-project`.
- An undeclared sibling is still `scope-out`, so the existing selftest row holds unchanged.
- The door refuses `run_script` with a cwd outside every declared root, with `run-script-cwd-outside-office`.
- The door refuses `git -C ../../Documents/deadlock-classic status` with `run-script-arg-outside-office`.
- The door refuses `run_script node -e ...` with `run-script-program-refused`.
- The door refuses `run_script wsl -d Debian cat ...` with `run-script-program-refused`.
- The door refuses `run_script` with an absolute sibling path and no project in the ticket, with `run-script-arg-outside-office`.
- A ticketed `run_script` with `@deadlock-classic` reads a sibling digest and returns it.
- The declared roots include the Debian-side projects in a later slice. If the transport is not
  available, the ticket says why. It must not silently omit them.
- The generated AGENTS file exists during a session and the session removes it on exit.