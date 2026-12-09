# DEVKIT-0001: the harness can carry a family project, and the gate agrees with the door

Status: open. Named by the owner's correction of 2026-12-07 and by the standing request. That
request is to make the devkit serve more family projects.

Project: `orchestration-devkit` in the office.

## Two defects, both measured in the live binary

### 1. `judge` permits what `write_file` refuses

Measured 2026-12-07, one session, one ticket (`T-CLASSIC-LANDING-0001`):

```
judge      candidate F:/Documents/deadlock-classic/site/landing-standards.json
           held: a typed act with a ticket and no interpolating construct

write_file path      F:/Documents/deadlock-classic/site/landing-standards.json
           scope-out: ... is outside the office root
```

The gate answers held and the door then refuses. That is the shape that made an unauthorised act
look sanctioned to this session. A gate that permits what the boundary forbids is not a gate.

The patch is small and belongs in `src/mcp.rs` `judge`, before the final `match`. When a candidate
is non-empty and `crate::act::inside(candidate, ticket)` returns an error, refuse with that error. Then
`judge` and `write_file` answer the same thing about the same path. The call site passes the
ticket, because §3 makes it mandatory. `act.rs` is unclaimed.
`mcp.rs` is lattice's, so the COORDINATION claim and handoff rows come first.

### 2. The generated AGENTS file refuses its own prose budget

Measured on `initialize`:

```
refused agents-file prose-refused: sentence-budget: a sentence in paragraph 2 has 20 words
```

`agents.rs` composes four facts at 18 words each. The fixture splice line is longer than the
budget it then enforces. So no file is generated at all. That confirms HANDOFF item 1 against the
binary rather than the source. The live session runs with no generated register.

Fix: split the splice sentence, or exclude the splice from the checked section. Add a selftest row
that fails when the generated body exceeds the budget. The row is worth more than the fix. This
defect is a check disagreeing with its own producer.

## 3. The capability the office actually needs: a declared project scope

The office exists to orchestrate family projects. Each one lives outside `act::OFFICE`. So `write_file`, `read_file`, `list_dir` and
`search` refuse all of them with `scope-out`. Project work has gone around that boundary, with the editor or through `run_script`.
The owner recorded that as a collision.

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
2. A path under `OFFICE` is admitted, as today.
3. A path under a declared root is admitted only when the ticket carries that project name. The
   form is `T-...@deadlock-classic`.
4. Everything else is `scope-out`, unchanged.

New refusals, each with a selftest row that must fire:

| refusal | when |
|---|---|
| `project-not-declared` | a ticket names a project the scope file does not hold |
| `ticket-does-not-name-the-project` | the path is under a declared root and the ticket names another project or none |
| `project-root-unreadable` | a declared root does not exist on this host |
| `scope-file-invalid` | the declaration is not the schema above |

What this does not do. It does not add a second boundary language, a flag or an `--allow` escape.
It does not let a ticket name a root that the declaration does not already hold. It does not
change the prose check. The declaration is a file the owner can read. A root that is not in it cannot be reached by any
ticket.

Why the ticket carries the project. The ticket is already the authorisation for the act. Making it
name the project keeps one authorisation object rather than two. It also makes a cross project act
say so in its own text.

## 4. `run_script` is the open door, and it already reaches every sibling

Measured 2026-12-07 in the live binary:

```
run_script sha256sum F:/Documents/deadlock-classic/site/landing.json   held, digest returned
run_script git -C F:/Documents/deadlock-classic status --porcelain    held, sibling status returned
```

`act::run` takes a program and arguments and never calls `inside`. The four path acts refuse a
sibling while a program reaches it. The collision record's digests were measured through that
door. A declared scope for four tools with an open door beside them is not a boundary.

### Design

`run` gains the ticket, and refuses by name:

| refusal | when |
|---|---|
| `run-script-cwd-outside-office` | the working directory resolves outside the office and not under a declared root |
| `run-script-program-outside-office` | the program resolves outside the office and not under a declared root |
| `run-script-arg-outside-office` | an argument resolves outside the office and the ticket does not name that project |

| `run-script-program-refused` | the program is neither an inspector (`git`, `sha256sum`, `where`), nor `cl`, nor an office build artifact |
| `run-script-subcommand-refused` | the git subcommand can write, such as `commit`, `push`, `checkout` or `reset` |

The program, its working directory and every argument fragment are resolved before the rule runs.
The kit runs inspectors, `cl` and office build artifacts, so a launcher can carry a path inside the office. A `..` segment, a symlink and a junction are judged by where they land, not by spelling. A path escape is refused before the
argument rule, so one condition has one code.
A bare name such as `sha256sum` or `git` resolves on PATH and stays permitted. A ticketed read of a
sibling is an act, not a bypass. The cwd defaults to the office. An interpreter or a transport is refused by name. A path check cannot see a path carried inside
its own text. The ticket rule is the one the path acts use. Any argument or directory under a declared root needs
`T-...@project`.

What this does not do. It does not parse a program's own file access. A program that opens a path
it was not given is outside this check. It also does not parse a git subcommand. A write through
`git commit` is not a path act this check sees. The record says so rather than implying a sandbox.

### The claim and handoff rows, as COORDINATION.md requires

`src/act.rs` is unclaimed. `src/mcp.rs` is lattice's, and the tool schemas do not change under this
design. The only mcp change is the judge patch above. Claim that patch in `evidence/claims.json`
and append the handoff row before either edit lands.

## Shipped, 2026-12-07

`src/act.rs` and one hunk of `src/mcp.rs` carry this design. `cargo build --release` is clean. The
selftest is **141/141 held**, including the fifteen new rows. The kit also runs cl and built artifacts, hashes with BLAKE3, signs envelopes, and writes records. The compiler temporary directory is the office, never the system drive.

The door proof. A read of `deadlock-classic/AGENTS.md` without `@deadlock-classic` is refused
`ticket-does-not-name-the-project`. With the project it returns 31194 bytes. `git -C
F:/Documents/deadlock-classic rev-parse --short HEAD` without the project is refused
`run-script-arg-outside-office`. With it the program returns `4e9b3bb`. `judge` now refuses the
same sibling path `write_file` refuses. Evidence: `evidence/selftest-boundary-2026-12-07.txt`,
`evidence/door-proof-2026-12-07.jsonl`, and the handoff row of the same date.

## Acceptance

- `judge` refuses a candidate outside every declared root with `scope-out`, the same answer
  `write_file` gives.
- A declared root with a matching ticket performs a write that returns the BLAKE3 digest.
- A declared root with a ticket naming another project is refused
  `ticket-does-not-name-the-project`.
- An undeclared sibling is still `scope-out`, so the existing selftest row holds unchanged.
- `run_script` with a cwd outside every declared root is refused `run-script-cwd-outside-office`.
- `git -C ../../Documents/deadlock-classic status` is refused `run-script-arg-outside-office`.
- `run_script node -e ...` is refused `run-script-program-refused`.
- `run_script wsl -d Debian cat ...` is refused `run-script-program-refused`.
- `run_script` with an absolute sibling path in its arguments and no project in the ticket is
  refused `run-script-arg-outside-office`.
- A ticketed `run_script` with `@deadlock-classic` reads a sibling digest and returns it.
- The declared roots include the Debian-side projects in a later slice. If the transport is not
  available, the ticket says why. It must not silently omit them.
- The generated AGENTS file exists while a session is connected and is removed on exit.
