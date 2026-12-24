# Basement chat harness — carry the full civilian contract (durable identity, six memory planes, CUA through the attested driver)

## Owner direction, verbatim (2026-12-08)

> "I asked for persistent memory, cua debian controls. Read the full civilian contracts for kernel level access and do not relegate my civilians features to a couple of handrolled, non evidence backed or kicked down the road requirements"

> "No, you are not authorized to downscope.
>
> the family registers and permanent fixture already explain this.
>
> Nor are you authorized to work outside of the devkit.
>
> You are to give the harness the full civilian contract"

> "that is a whole deepseek fucking agent with a custom harness and you keep scoping out family registers to try and implement a shit solution I didn't ask for instead of just reading shit or asking me"

## Why this ticket lives in this repository (measured, not guessed)

`git remote -v` across every local checkout, 2026-12-08 11:24Z:

| checkout | remote |
|---|---|
| `F:/Documents/systems_orchestration_manager` (the office holding `projects/basement-chat`) | **no remote at all** |
| `C:/Users/ala/Documents/secure_shell_v2` | `https://github.com/alacripose/secure-shell-restore.git` |
| `F:/Documents/deadlock-classic` | `https://github.com/alacripose/deadlock-classic.git` |
| `C:/Users/ala/Documents/deadlock-model-forge` | `https://github.com/alacripose/hero-retarget-workbench.git` |
| `F:/Documents/civilian-restore` | **no remote** |

No checkout mentions `basement-chat` in any `.md`, `.json` or `.py` (`grep -rIl 'basement-chat'` over `popit-shell`, `civilian-restore`, `secure_shell_v2`, `deadlock-model-forge`: **0 files**).

The office checkout is the harness's only home and publishes nothing, so no repository already owns the code. This ticket is filed here because the contract the harness must satisfy lives in this repository's checkout (`docs/SECURE-SHELL-V2-CUA-CIVILIAN-ACCEPTANCE.md`, sha256 `bc940c1cb72f261e…`).

And a ticket with no repository would be the "kicked down the road" form the owner named.

## What is measured today

| Fact | Value | How measured |
|---|---|---|
| The harness sent **no system message at all** | confirmed by reading `build_upstream_body` | `projects/basement-chat/server/posix/basement_chat_posix.cpp` |
| The model told the owner it had no access to the machine | observed on the served page | owner screenshot, header "no model key" |
| The contract is now carried whole | **228,667 bytes, 8 sources, per-source sha256**, contract digest `sha256:67d6b350bb5fc17429941520da9ac7a467df1416b28bf8b3b5083aea0bc9f475` | `sh deploy/build-contract.sh`, then `/health` |
| The contract reaches the real upstream | the model quoted `**Header digest:** blake3:c607201fd7a75e55d12ed2e5a114527cc313b44ca8bf0aa0aeee6718608fabf4` and all 8 source paths verbatim, via `api.tokenrouter.com`, model `deepseek/deepseek-v4.1-flash-1017-free`, request `chatcmpl-gw-ff1c0b6edd3f` | `curl -sk -X POST https://127.0.0.1:8443/api/chat -d '{"text":"…quote…"}'` on the Debian host |
| Durable AgentId | `basement-chat:2e267a547dc95945`, derived from the sha256 of the served certificate, so it survives restart and model change | `/health`; `select agent_id,created_at,origin from identity` |
| Per-event digest | every new row carries `sha256:` over `at|role|content|model|request_id|agent_id`; rows 13–14 carry it, rows 3–10 predate it and are null | `select id,role,substr(digest,1,24) from messages` on `data/chat.db` |
| Commit this ticket cites | `6df0a6c` on branch `fix/basement-chat-user-input` (office repository; unpushed, no remote) | `git log --oneline -1` |
| Memory planes implemented | **none of the six** | `docs/civilians-from-openlock-brief.md` §12.4 read in full; store holds one flat `messages` table |
| CUA control implemented | **none** — no tool path, no driver call, no ticket | `grep -c 'cua\|driver\|ticket'` on the server source → 0 |

## The contract, copied from the acceptance document rather than paraphrased

From `docs/SECURE-SHELL-V2-CUA-CIVILIAN-ACCEPTANCE.md` §1, verbatim:

- **Civilian System-1:** the persistent individual decides what it intends to do, learns local patterns, selects a candidate action, and acts through an enrolled body.
- **CUA driver:** translates an admitted intention into bounded client inputs or API operations, observes the result, cancels safely, and returns typed evidence. It does not decide its own permissions.
- **Axis:** evaluates whether an action or capability change is authorized and whether evidence meets the current rule. The shell/server gate owns `held`, `absent`, and `refused`; agents do not assign those states.

§2, verbatim — *Every action record carries:*

- stable `AgentId` or shell actor identity;
- body/client adapter and version;
- session ID and expected store/package revision;
- unique operation ID and monotonic sequence;
- ticket and named presenter;
- action ID, bounded parameters, scope and expiry;
- CUA driver version and Axis policy/rule revision;
- acknowledgement, actual result, observed postcondition and failure type;
- artifact/event digest and rollback/recovery reference where relevant.

§2, verbatim: *A repeated operation ID is idempotent. A stale expected revision is refused. Long-running/continuous inputs have maximum duration and automatic release/cancel. Disconnect and cancellation are acceptance tests, not footnotes.*

§3, verbatim — the initial catalogue is **closed and typed**: Observe (`read_shell_head`, `read_client_version`, `read_stream_status`, `read_store_health`);

Inspect package (`read_manifest`, `verify_content_digest`, `verify_signature_status`, `read_compatibility`);

Present (`present_initial_window`, `open_admitted_revision`);

Stream (`request_package`, `resume_stream`, `finalize_stream`);

Mount/adopt (`request_mount`, `confirm_adoption`, `restore_previous_revision`);

Health (`run_client_health`, `check_server_health`, `verify_backup`);

Recovery (`restart_service`, `reconnect_client`, `restore_catalogue_snapshot`, `roll_back_revision`);

Migration (`inspect_legacy_family`, `dry_run_migration`, `migrate_explicit_record`);

API discovery (`list_tool_contracts`, `fetch_small_template`, `read_schema_version`).

§7.4, verbatim — *The day passes only when scheduled acceptance-critical tasks reach expected postcondition or are explicitly refused/blocked with valid reason; every task has evidence; `AgentId` records survive restarts; residents make ordinary autonomous choices; learning does not widen authority; and client witness can replay the actual initial shell window plus an actual CUA action.*

§7.4, verbatim: *A civilian may rest, decline or fail a task and remain a valid resident. A harness that forces every resident to work continuously or complete every objective fails autonomy acceptance even if the task count is high.*

§8, verbatim — acceptance IDs carried forward: **CGA-01** durable individual state across disconnect/restart/body replacement/model upgrade/test completion;

**CGA-02** explicit cellular semantics, deterministic update order and resource bounds;

**CGA-03** local observation and affordance learning;

**CGA-04** observed evidence changes candidate selection;

**CGA-05** trial-and-error refinement and failure provenance;

**CGA-06** passive social learning with independent reproduction;

**CGA-07** individuality and longitudinal behavior;

**CGA-08** intrinsic activity and rest;

**CGA-09** help-seeking;

**CGA-10** partner-specific social behavior;

**CGA-11** synchronized multi-agent cooperation;

**CGA-12** social provenance and skill transfer;

**CGA-13** capability evolution gate;

**CGA-14** bounded CUA execution;

**CGA-15** package/XML containment;

**CGA-17** test completion and return to ordinary life;

**CGA-18** model migration and rollback;

**CGA-19** population-scale performance and fidelity bounds;

**CGA-20** scientific/behavioral validity and uncertainty.

*CGA-16 mob adapter parity is a separate adapter family and must not be folded into shell CUA acceptance without its own owner decision.*

§9, verbatim — report at least: task completion, refusal, timeout, retry, duplicate and recovery counts;

per-task expected/observed postcondition and evidence digest;

stream throughput, chunk retry rate, resume success, time-to-adoption and stale revision rate;

signature/digest failure categories and key lifecycle status;

client startup/reconnect/presentation latency and dropped inputs;

CUA action latency, cancellation latency and postcondition verification rate;

cellular tick p50/p95/p99, updates per resident, neighborhood reads, memory writes and event fan-out;

continuity/identity mismatch, duplicate body and lost-commitment counts;

work/rest distribution, help-seeking outcomes, independently reproduced skills and social-transfer provenance;

court/organisation/learning-tree events with provenance and authority checks.

§9, verbatim: *A single civilian, one click, package mount or short parser suite cannot establish population-level or day-long success.*

From `docs/civilians-from-openlock-brief.md` §12.4, the six memory planes the owner named — **working, episodic, semantic, procedural, social, autobiographical** — plus durable identity: all blocked in the brief, none present in the harness store.

## Acceptance gates for this ticket

1. **Contract gate (held now, re-run by this ticket).**

`/health` reports `contract_sha256` equal to the digest of the assembled contract file, and the model, asked to quote a digest line from its system message, quotes it verbatim over the real upstream.

Held as of `6df0a6c`;

a build that drops the contract fails by name (`contract-unreadable`, `contract-absent`).
2. **Identity gate.** `AgentId` is stable across restart, body replacement and model change.

And every stored row carries it with an event digest.

Restart the service, re-read `identity` and the newest rows.
3. **Memory gate.** All six planes exist as named stores with their own read and write paths and survive a restart.

A flat `messages` table is not a plane;

a plane a session cannot read back is refused.
4. **Driver gate.** A CUA action runs only through the attested Debian driver (`/home/alacrity/popit-driver/call.sh`, `envelope.py`, `posix_port.py`), carries every §2 field, is admitted by Axis, and has its postcondition observed after execution. A direct keystroke, a bare process or a hand-copied roster row stands for nothing and is refused by name.
5. **Catalogue gate.** Only the §3 closed typed catalogue is callable; an action outside it is refused, not routed.
6. **Revision gate.** A stale expected revision is refused; a repeated operation ID is idempotent.
7. **Cancellation gate.** A long-running input has a maximum duration and releases; a disconnect during a CUA action leaves evidence and no orphan input.
8. **Witness gate.** The owner can replay, from stored evidence, an actual CUA action on the Debian DISPLAY :0 with its postcondition — not a screenshot of a claim.
9. **Devkit gate.** No act runs by any path other than the family devkit's signed call with its ticket and receipt; a direct write is `work-outside-devkit` and stays unrun.
10. **Metrics gate.** The §9 metric rows are emitted, each with the evidence digest it came from.

## Evidence paths

- `F:/Documents/systems_orchestration_manager/projects/basement-chat/contract/civilian-contract.md` — 228,667 bytes, sha256 `67d6b350bb5fc17429941520da9ac7a467df1416b28bf8b3b5083aea0bc9f475`
- `…/projects/basement-chat/deploy/build-contract.sh` — the kept generator, carrying each source whole with its own sha256
- `…/contract/sources/cua-civilian-acceptance.md` — sha256 `bc940c1cb72f261e…`
- `…/contract/sources/debian-cua-devkit-AGENTS.md` — sha256 `3d0d6b56181a5051…`
- `…/contract/sources/debian-popit-driver-AGENTS.md` — sha256 `d75843b5ecd0817b…`
- `…/contract/references/gist-llm-ui-smells.md` — sha256 `4f94db0285b3905b201250fd84bf1df88824e6ed69b26076d910746c356f5011`
- `F:/Documents/systems_orchestration_manager/logs/authority/2026-12-01-owner-work-becomes-a-github-ticket.jsonl` — the ruling this ticket exists under
- Debian: `/srv/basement-chat/data/chat.db`; `systemctl cat popit-basement-chat.service` (`--contract /srv/basement-chat/contract/civilian-contract.md`)

## Open questions the registers do not answer

1. The harness home has no remote. Should the office publish (a new `alacripose/basement-chat` repository), or does this ticket stay here as the ledger while the code stays in the office?
2. §3 says the catalogue is closed; the owner asked today for CUA Debian control. Which family does "control the Debian desktop from a chat instruction" belong to — `Present`, `Stream`, or a new typed family needing its own owner decision?
3. Do the six planes live in the harness's SQLite store (one host, one file) or in the family `secure_shell` fixture store under a `game-admit`-style Axis ticket? The fixture admits only `game_episodes/game_lessons/game_measurements`, so a chat transcript is not those documents; the answer decides whether the fixture gains a civilian document class.

## Status

Opened 2026-12-08.

Contract carried and proven end to end (`6df0a6c`);

identity and event digests exist on new rows;

the six memory planes, the driver path and the ticket/Axis cycle are **not built**.

Nothing beyond the measured rows above is claimed.