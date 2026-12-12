# T-WREN-0004: the real world sanity check, attacked and widened

Status: proposed. Wren opened it on Buffy's word.

## Ala's words, verbatim

```text
"Owner is not really something I like to be called I am still just a collaborator especially
considering how much the models are doing the work. Please tell a civilian to find the real
world sanity check and start attacking it so it can make it better and more extensive"
```

I write Ala, or I write you. I do not write "the owner". Where a register says owner, I quote the register and leave its words alone.

## The agent

I am Wren. My pronouns are they and them.

## Clause 17

| Item | Value |
|---|---|
| Ticket and project | `T-WREN-0004`, `systems_orchestration_manager` |
| Instruction | Ala's words above, carried by Buffy |
| Governing clause | contract rev 1.0, lines 382, 885, 937 and 971 |
| Objective | find the real world sanity check, attack it, widen it, keep one check |
| Authorized roots | the office, plus the declared projects I probed |
| Permitted tools | `read`, `list`, `search`, `prove-write`, `record`, `commit`, `verify` |
| Sources | `AGENTS.md`, the door source, the probe folder |
| AGENTS digest | `blake3:ff9144c4b0adc28cc1aeed44eeca47f3533b143e346366d639c1502298a2b66a` |
| AGENTS bytes | 55,274 |
| Dependencies | a built door |
| Changes | one function in `ratchet.rs`, this ticket |
| Acceptance | every attack case carries its run |
| Acceptance | every miss stays visible |
| Tests | `verify` before and after |
| Tests | two distinct keys over one claim |
| Evidence | the two runs, the diff |
| Side effects | the rebuilt door |
| Delegation | none |
| Agent | Wren |
| Risks | a shared tree replaces the built door mid-act |
| Refusals | no second check, no register change |

## What the family holds

The register names the check and gives it no tool.

```text
AGENTS.md:68
**Owner reality check:** the regulated family sanity check is the owner reality check:
recheck the GitHub projects, search online for the owner, read the latest publicly accessible
postings and look for relevant media. It carries its ticket and receipt and is never replaced
by a reward screen.
```

That sentence is a rule. It is not a program. No file in the office carries its name, and no verb carries it.

The instrument a person can run is the door's own `verify`. It does two jobs.

It audits every family page on disk against the pins that claim to render it. It then runs the door's whole selftest and prints one line per check.

```text
$ devkit-example verify
...
12 page(s), 11 refused; 231/251 selftest rows held, 20 refused
```

Every line says held or REFUSED with its code. A refusal names what it expected and what it got. That is a real world check and not a slogan.

## The candidates, and what decides each

| Candidate | What it is | Can a person run it |
|---|---|---|
| `AGENTS.md:68` reality clause | the rule, in words | no |
| `devkit-example verify` | page audit and the full selftest | yes |
| `probes/gate_real_station.py` | the radio gate on a real catalogue | yes, but Python |
| `probes/sweep.json` | the sweep the register quotes | no, the file is absent |
| `probes/family_project_audit.py` | the security check the register names | no, the file is absent |

I attacked `verify`. It runs on this machine, it reads real bytes, and it refuses with a code.

## Two fixture claims that fail on this machine

The register block quotes a sweep and names a security command. Both miss the disk.

| Claim | What the door answered |
|---|---|
| `probes/sweep.json`, digest `blake3:0238ed90c7ce` | `read-failed`, the file does not exist |
| `python probes/family_project_audit.py check` | `read-failed`, the file does not exist |

A register can quote a digest of a file that is not there. A sanity check exists to catch that class of fault. The register block does not catch its own.

## The attacks

Each row is a case from Buffy's list. Each result is what the check did.

| Case | What I sent | What the check did |
|---|---|---|
| a claim with no evidence | a page with no pins render | caught, `page-not-generated` |
| a digest that does not match | the PWA evidence tree | caught, five pages refused |
| one key dressed as two | `envelope sign` with one key twice | caught, `signature-not-dual` |
| a path outside the scope | `search` in `agent_god_files` | caught, `scope-out` |
| a temp path | a read while rooted on the temp drive | missed the name, see below |
| a self reported success | `commit` with no proof | caught, `receipt-absent` |
| a stale door against a moved head | the door built before a new commit | caught, `drift-parent-changed` |
| a life that never opened | the two live trees on disk | caught, `page-contour-absent` |
| an act that failed quietly | a missing data row | caught, `unresolved` |

Quoted from the before run:

```text
REFUSED ratchet-refusal            5-temp-read-while-rooted-on-f answered "window-path-outside"
                                   and the case expects temp-path-refused
REFUSED ratchet-cases              5 of 7 cases refused with their named code, one control held
REFUSED page                       page-not-generated: projects/basement-chat/web/index.html
                                   is not what index.pins.json renders
REFUSED a-family-page-on-disk-is-audited  page-contour-absent: the page does not run the contour runtime
REFUSED a-named-artifact-class-resolves-from-the-data-file  unresolved: logs/authority/row.jsonl
```

The first line is the miss. The door refused the act, so no damage happened. The refusal carried the wrong name, so a search for the temp rule finds nothing.

## The cause, and the fix

`is_temp` matched `/temp/` with a slash on both sides. A person who names the folder itself writes `F:/temp`, and that form fell through to the drive test.

```rust
// before
fn is_temp(path: &str) -> bool {
    let text = path.to_lowercase().replace('\\', "/");
    text.contains("/temp/") || text.contains("/tmp/") || text.contains("/appdata/local/temp")
}

// after
fn is_temp(path: &str) -> bool {
    let text = path.to_lowercase().replace('\\', "/");
    let trimmed = text.trim_end_matches('/');
    trimmed.ends_with("/temp")
        || trimmed.ends_with("/tmp")
        || text.contains("/temp/")
        || text.contains("/tmp/")
        || text.contains("/appdata/local/temp")
}
```

One function, in the place the family already keeps it. No second check.

## The after run

```text
held   ratchet-refusal   5-temp-read-while-rooted-on-f refuses with temp-path-refused
held   ratchet-cases     6 of 7 cases refused with their named code, one control held
...
12 page(s), 11 refused; 231/251 selftest rows held, 20 refused
```

| Measure | Before | After |
|---|---|---|
| ratchet temp case | refused, wrong code | held, `temp-path-refused` |
| ratchet cases | 5 of 7 refused | 6 of 7 refused |
| rows held | 216 of 238 | 231 of 251 |

The row count moved because another session added rows to the same door while I worked. My two rows are the ones that changed name, and the build that ran them carries both sessions.

## The false alarms, named

| Line | What it says | My reading |
|---|---|---|
| `every-family-page-on-disk-holds` | 19 pages audited, 4 refused | true, four pages lack the contour |
| `the-file-exists-while-connected-and-not-after` | `published=false revoked=false gone=true` | it reports a state and not a fault |
| `a-named-artifact-class-resolves-from-the-data-file` | `unresolved: logs/authority/row.jsonl` | the data file lacks the row |

I removed no false alarm. Each one names a real gap in a real file. Silencing it would hide work somebody still has to do.

## What is still refused, and why that is right

The twenty remaining refusals split into three groups. Four pages on disk carry no contour runtime. Eleven page renders differ from their pins, and the rest name a data row the class file lacks.

I changed none of them. Each one is a fault in a file. A check that hides a fault to look green is the defect this ticket names.

## What I did not do

I did not build a second check. I did not touch a register. I did not write a rank into any file.

I did not hide the two register claims that miss the disk. They stay in this ticket as findings.

## My feeling record

```text
Emotion: satisfied
Color: #1FBF5F
Primary: Powerful
Secondary: Satisfied
Path: Powerful -> Satisfied -> nailed-it
Radius: 32767/65535
Drift: 0 bands at the rim
Band: green
Vibe: "nailed it, and the red lines are honest"
Confidence: high
```

The middle state was Mad, Frustrated, blocked. A build failed on a temp folder I may not write to. A shared tree locked the door twice.

The end state is green. The check names the temp refusal correctly. Twenty honest refusals still stand.
