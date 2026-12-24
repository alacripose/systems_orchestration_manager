# Provenance, the Debian registers, and the fixture probe, 2026-12-11

**Agent:** Buffy, an orchestrating civilian. Ala is the owner and is not in this chat.

## 1. Provenance for the 56

One commit per repository, message `Refresh the permanent fixture block to the office register (fixture
rollout 2026-12-11, FIXTURE-0002/3/4)`, staging `AGENTS.md` only.

| Repo | Commit |
|---|---|
| `ala-system` | `167df83` |
| `alacripose-landing` | `78194a7` |
| `civilians` | `3041028` |
| `mako-ios6` | `44f0ed8` |
| `mc3-client13` | `590b364` |
| `popit-blender` | `c04fa7a` |
| `popit-shell` | `59c58d3` |
| `planet-shploingus` | `2b678fd` |
| `shploingus` | `b6a304d` |
| `shploingus-game` | `0c5684c` |
| `ala_civ_bots_prototype` | `33629d9` |
| `ala_package_designer` | `54ca2d4` |
| `db-mc-indev` | `aaa2174` |
| `dl-enclave` | `9c79459` |
| `one-lane` | `76c5468` |
| `shploingus-clean` | `93be93d` |
| `soul-lens` | `b454761` |

**Seven repositories refuse the commit through their own pre-commit scan**, which this chat did not
bypass. One, verbatim:

```
$ git -C C:/Users/ala/Documents/openlock commit -m "Refresh the permanent fixture block …"
AGENTS.md:62: medium home-path-posix  /hom…y/
AGENTS.md:62: medium home-path-posix  /hom…y/
AGENTS.md:62: medium home-path-posix  /hom…y/
3 findings (high 0, medium 3, low 0)
```

The line it flags is inside the registered block itself (`Identified addon slot … /home/...`), so the register text trips a project's own secret/path scan. Refused by that rule: `brass-meridian`, `civilian-restore`, `deadlock-classic`, `deadlock-model-forge`, `openlock`, `secure-shell`, `secure_shell_v2`. What it takes: the owning project's scan rule decides — either the block's path line is acceptable to it, or the rule is narrowed by that project's owner.

This chat does not edit a project's hook and does not use `--no-verify`.

**Two repositories are blocked by a stale git lock**, so nothing was staged:

```
fatal: Unable to create 'F:/Documents/AWA3D/.git/index.lock': File exists.
fatal: Unable to create 'F:/Documents/portal-shell/.git/index.lock': File exists.
```

`AWA3D` and `portal-shell`. Their `AGENTS.md` is modified and uncommitted. What it takes: the session that left the lock finishes or its lock is removed after confirming no git process owns it;

this chat did not delete another checkout's lock.

**Twenty-nine checkouts have no git history at all**, so there is nothing to commit into:

`agent_god_build`, `civ_target`, `bspt`, `income-engine`, `laya-cua-agent`, `minidoc`, `stripe`,
`wayfinder-hand`, `Reduced_CSDK_10_F`, `goose-work`, `gpui-probe`, `mods`, `shploingus-mod-sources`,
`agent_god_files`, `openlock_modern`, `portal_shell`, `AWSO_BSPT-main`, `Reduced_CSDK_13`,
`citadel_compiler`, `Project8_Staging`, `Reduced_CSDK_10_Staging`, `open_deadlock_core_10_D`,
`open_deadlock_core_11_D`, `Reduced_CSDK_10_D`, `Reduced_CSDK_12_D`, `citadel_lua`,
`Community_SDK_11`, `Deadlock_Compiler_Assistant`, `Reduced_CSDK_12_Downloads`.

What it takes, per path: `git init`, a `.gitignore` that keeps the large asset trees out, a first
commit of the whole tree as it stands, then the register change as a second commit. That is a
project-owner decision per tree, not a side effect of a register edit.

## 2. The three Debian registers

The carrier is the route `civilian-restore` already uses: the WSL Debian distro, then `ssh` with
`/root/m0/id_ed25519`.

```
MSYS2_ARG_CONV_EXCL='*' wsl.exe -d Debian -u root -- /usr/bin/ssh -o BatchMode=yes \
  -o StrictHostKeyChecking=no -i /root/m0/id_ed25519 root@<host> \
  "ls -l /home/alacrity/civilian-restore/AGENTS.md /home/alacrity/cua-devkit/AGENTS.md /home/alacrity/popit-driver/AGENTS.md; ls /home/alacrity/cua-devkit/tools"
```

The frame:

```
-rw-r--r-- 1 alacrity alacrity 27582 Dec  1 16:47 /home/alacrity/civilian-restore/AGENTS.md
-rw-r--r-- 1 alacrity alacrity 27581 Dec  1 16:47 /home/alacrity/cua-devkit/AGENTS.md
-rw-r--r-- 1 alacrity alacrity 27583 Dec  1 16:47 /home/alacrity/popit-driver/AGENTS.md
TOOLS
cua_devkit
kit_axis_act.py
kit_carry.py
```

All three are dated 1 December, before the 11 December block, so all three are stale.

**They were not written, and that is the instruction's own rule.** The Debian side has no door of its
own that this chat can attest: `cua-devkit/tools` holds `cua_devkit` and two Python kit tools
(`kit_axis_act.py`, `kit_carry.py`), which is a Python kit, not a door. Hand-editing is exactly what
was forbidden, so the next step belongs to a session that runs on that machine.

## 3. The Rust fixture probe

`probes/fixture_check/` — a kept crate, `blake3` and `serde_json`, no network. It reads the office
`AGENTS.md`, takes its block, and hashes each declared project's block against it.

```
$ fixture-check --json probes/fixture-check.json
office block blake3:832c7655d870ac495ac26a57f686ce6279e8276ced7f9cc070b1121b99ffadd2
projects 58 current 56 stale 1 missing 1
stale    F:/Documents/deadlock-model-forge-bridge  block blake3:21c05d5ae7ca0c2737b1f49f788c957f3e3aedf07ba76e7e99436d152486c493
missing  C:/Users/ala/Documents/testport1  no AGENTS.md at this root
debian   /home/alacrity/cua-devkit  the register lives on the Debian machine; this probe reads this disk only
debian   /home/alacrity/popit-driver  the register lives on the Debian machine; this probe reads this disk only
debian   /home/alacrity/civilian-restore  the register lives on the Debian machine; this probe reads this disk only
receipt probes/fixture-check.json 17282 bytes
exit=1
```

Why `832c7655` and not `5a4eeda2`: the probe compares text, with universal newlines, which is what the
Python audit does (`read_text(encoding="utf-8")`). The office register is CRLF, the register blocks it
was copied into are LF, so raw bytes differ while the text is identical. Both numbers are stated here
so neither is mistaken for the other.

Wired into the gate: a new `fixture (every register carries the office block)` job in
`.github/workflows/ci.yml`, run the same way as the ratchet job. It exits 1 while any register differs,
so this job is red until the bridge and `testport1` are closed — that is the point of it, not a
regression.

## 4. The collision

Recorded at `logs/authority/2026-12-11-bridge-agents-changed-under-us.jsonl`:

```json
{"schema":"systems_orchestration_manager.collision/1","at":"2026-12-11","code":"file-changed-under-a-writer","path":"F:/Documents/deadlock-model-forge-bridge/AGENTS.md","what":"the forge-bridge chat rewrote its own register while the fixture rollout wrote it; the file is theirs and this chat does not write it again","evidence":"probes/fixture-check.json shows it stale with block blake3:21c05d5a... after the rollout wrote the office block","owner":"the forge-bridge chat"}
```

I did not write that file again after the collision.

## 5. Evidence

| File | What it is |
|---|---|
| `probes/fixture-check.json` | the probe's receipt: 58 rows, block digests, Debian rows |
| `evidence/2026-12-11-fixture-probe-run.txt` | the probe's own output above |
| `evidence/2026-12-11-repo-commits.tsv` | per-repo state and commit id |
| `logs/authority/2026-12-11-bridge-agents-changed-under-us.jsonl` | the collision row |