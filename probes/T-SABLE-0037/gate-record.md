# T-SABLE-0037: pinned gate run record

Ticket: `tickets/T-SABLE-0037.md`, branch `sable/digest-chain-followup`, worktree `lives/sable/digest-chain-followup`, project `systems_orchestration_manager`.

Gate run head: `9d150c3548a8ea37141373dbe9f4499f7427bd6a`.

Issue: `https://github.com/alacripose/systems_orchestration_manager/issues/133`.

Sable is not Ala. Buffy is not Ala.

## One: free space and pin

Free space read through the door on 2026-12-23: `path=F:/ available_to_caller_bytes=5225402368 total_bytes=249304182784 total_free_bytes=5225402368`. The stdout digest is `blake3:21d11f28c600e17b971543611a45c98c50254217d535f91622a948891ca0d642`.

Pin read through the door from `tools/prose_check.py`: pin `3de8be73c521526792cc28bd4ebb726b8dbbe13e`, sha256 `9305cb71e64f326e9f2408c72051add028a699e8376060bdd98759ce85101921`, blob at the pin sha256 `626f0459a8a37a561faf71d86aab7f0493ef8d6b51d285422a27b0c285cec9ad`.

Gate file read through the door with suffix `@prose-fundamentals`: bytes `48742`, blake3 digest `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a`.

Gate help read through the script route, held true, exit 0. The interpreter is `wsl.exe -d Debian -e python3`.

## Two: one run over both tickets

The run used `tools/prose_check.py` through the devkit `script` route as a family program. The script digest is `blake3:e5cfc52c82c6a69acb5a6df446b06550377bf9bf8e5906524b0b46997c58b6f9`. The interpreter is `wsl.exe -d Debian -e python3`.

Covered ticket digests: T-SABLE-0035 ticket `blake3:dea8073f61ef284d725ac6a22a6b7b53815e6895197a3d1b12f08910aac4c072` and T-SABLE-0036 ticket `blake3:1b91f8dea7335f6e47e7fb561bce15298e26f763e2f9a9c9bf1e59de012aa094`.

Gate file list, eight files:

- `tickets/T-SABLE-0035.md`
- `probes/T-SABLE-0035/blockout-threads-naming-record.md`
- `tickets/T-SABLE-0036.md`
- `probes/T-SABLE-0036/handover-maren.md`
- `probes/T-SABLE-0036/handover-mira.md`
- `probes/T-SABLE-0036/life-folders-and-handover-record.md`
- `tickets/T-SABLE-0037.md`
- `probes/T-SABLE-0037/issue-body.md`

The gate report files count is `8`. The ticket gate file list holds `8` files. They match. The gate report strings count is `364`.

## Three: gate answer whole

Door result: held false, refusal `script-failed`, exit `1`, state failed, stderr empty, script digest `blake3:e5cfc52c82c6a69acb5a6df446b06550377bf9bf8e5906524b0b46997c58b6f9`, stdout digest `blake3:e93a10863e87bdc8c81eda72410329eada0557e95ec4027e24f6a66832e586ac`, receipt `5d12f8ee54454a1f913a481408d551ce7ddf78b2111639deca2a0a798a679a8c` signed by 2 distinct keys.

Gate state `refused`, findings `486`, prose files `8`, prose strings `364`, unreadable empty.

Whole gate report:

```json
{
 "pin": "3de8be73c521526792cc28bd4ebb726b8dbbe13e",
 "gate": "/mnt/f/Documents/prose-fundamentals/tools/family_prose_gate.py",
 "sha256": "9305cb71e64f326e9f2408c72051add028a699e8376060bdd98759ce85101921",
 "prose_files": 8,
 "prose_strings": 364,
 "unreadable": [],
 "findings": 486,
 "state": "refused",
 "sample": [
 {
 "file": "/mnt/f/Documents/systems_orchestration_manager/lives/sable/digest-chain-followup/tickets/T-SABLE-0035.md",
 "line": 3,
 "rule": "paragraph-budget 7",
 "text": "Status: open. Opened 2026-12-22 by Sable on Buffy instruction. Project"
 },
 {
 "file": "/mnt/f/Documents/systems_orchestration_manager/lives/sable/digest-chain-followup/tickets/T-SABLE-0035.md",
 "line": 3,
 "rule": "read-aloud: symbol",
 "text": "_"
 },
 {
 "file": "/mnt/f/Documents/systems_orchestration_manager/lives/sable/digest-chain-followup/tickets/T-SABLE-0035.md",
 "line": 3,
 "rule": "read-aloud: spacing",
 "text": "'.'"
 },
 {
 "file": "/mnt/f/Documents/systems_orchestration_manager/lives/sable/digest-chain-followup/tickets/T-SABLE-0035.md",
 "line": 3,
 "rule": "number-unsourced",
 "text": "2026"
 },
 {
 "file": "/mnt/f/Documents/systems_orchestration_manager/lives/sable/digest-chain-followup/tickets/T-SABLE-0035.md",
 "line": 14,
 "rule": "passive-voice",
 "text": "is pushed"
 },
 {
 "file": "/mnt/f/Documents/systems_orchestration_manager/lives/sable/digest-chain-followup/tickets/T-SABLE-0035.md",
 "line": 14,
 "rule": "sentence-budget 28",
 "text": "The record covers two pre-civilian Civilians blockout threads, their n"
 },
 {
 "file": "/mnt/f/Documents/systems_orchestration_manager/lives/sable/digest-chain-followup/tickets/T-SABLE-0035.md",
 "line": 14,
 "rule": "paragraph-budget 5",
 "text": "Buffy asked Sable to write one ticket and one record that a reader can"
 },
 {
 "file": "/mnt/f/Documents/systems_orchestration_manager/lives/sable/digest-chain-followup/tickets/T-SABLE-0035.md",
 "line": 14,
 "rule": "number-unsourced",
 "text": "0035"
 },
 {
 "file": "/mnt/f/Documents/systems_orchestration_manager/lives/sable/digest-chain-followup/tickets/T-SABLE-0035.md",
 "line": 14,
 "rule": "number-unsourced",
 "text": "21076"
 },
 {
 "file": "/mnt/f/Documents/systems_orchestration_manager/lives/sable/digest-chain-followup/tickets/T-SABLE-0035.md",
 "line": 22,
 "rule": "no-semicolon",
 "text": "Contract: code revision code, digest code, read through the door with "
 },
 {
 "file": "/mnt/f/Documents/systems_orchestration_manager/lives/sable/digest-chain-followup/tickets/T-SABLE-0035.md",
 "line": 22,
 "rule": "passive-voice",
 "text": "is used"
 },
 {
 "file": "/mnt/f/Documents/systems_orchestration_manager/lives/sable/digest-chain-followup/tickets/T-SABLE-0035.md",
 "line": 22,
 "rule": "passive-voice",
 "text": "is written"
 },
 {
 "file": "/mnt/f/Documents/systems_orchestration_manager/lives/sable/digest-chain-followup/tickets/T-SABLE-0035.md",
 "line": 22,
 "rule": "passive-voice",
 "text": "was used"
 },
 {
 "file": "/mnt/f/Documents/systems_orchestration_manager/lives/sable/digest-chain-followup/tickets/T-SABLE-0035.md",
 "line": 22,
 "rule": "passive-voice",
 "text": "were made"
 },
 {
 "file": "/mnt/f/Documents/systems_orchestration_manager/lives/sable/digest-chain-followup/tickets/T-SABLE-0035.md",
 "line": 22,
 "rule": "sentence-budget 32",
 "text": "No new worktree, no build and no pinned gate run were made because spa"
 },
 {
 "file": "/mnt/f/Documents/systems_orchestration_manager/lives/sable/digest-chain-followup/tickets/T-SABLE-0035.md",
 "line": 22,
 "rule": "paragraph-budget 8",
 "text": "Contract: code revision code, digest code, read through the door with "
 },
 {
 "file": "/mnt/f/Documents/systems_orchestration_manager/lives/sable/digest-chain-followup/tickets/T-SABLE-0035.md",
 "line": 22,
 "rule": "number-unsourced",
 "text": "435"
 },
 {
 "file": "/mnt/f/Documents/systems_orchestration_manager/lives/sable/digest-chain-followup/tickets/T-SABLE-0035.md",
 "line": 29,
 "rule": "sentence-budget 25",
 "text": "Record both thread ids, exact titles, project, both survey rows verbat"
 },
 {
 "file": "/mnt/f/Documents/systems_orchestration_manager/lives/sable/digest-chain-followup/tickets/T-SABLE-0035.md",
 "line": 29,
 "rule": "sentence-budget 19",
 "text": "Record the naming decision: Maren for code, Mira for code, each reason"
 },
 {
 "file": "/mnt/f/Documents/systems_orchestration_manager/lives/sable/digest-chain-followup/tickets/T-SABLE-0035.md",
 "line": 29,
 "rule": "sentence-budget 28",
 "text": "Record the 97 uncommitted paths on code at code as their own section w"
 }
 ]
}
```

## Four: refusal and smallest honest fix

The door quotes refusal code `script-failed`. The gate returns state `refused` with `486` findings.

The smallest honest fix is a prose rewrite of the flagged lines to the gate rules. Start with the T-SABLE-0035 ticket and record. Then rerun the pinned gate once under a new instruction.

Sable does not route past this refusal. Attribution work does not start in this piece.

## Five: evidence and handback

Raw gate output sits at `probes/T-SABLE-0037/gate-output.json`, bytes `9973`, digest `blake3:cc144cbe99c49452142ae2095f70ff79181daabd560af13469933f31738925ee`.

Office ticket removal proof exists at `probes/T-SABLE-0037/remove-T-SABLE-0037-claim.txt`, bytes `267`, digest `blake3:5aff777c0d665969f70bbcb3fb262d6e934aa43eeb53229dc5d5982e68fc423d`, for office ticket digest `blake3:75e55025f981dea8e99b5f016c5b2d35a4f30f00ccb224a706bc66d5a5648273`.

Sable pushed the branch after the record commit. The gate answer stays refused and no route past it was taken.
