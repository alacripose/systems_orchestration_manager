# Source identity for this record

Every result in this folder is tied to these bytes and this revision. A later run that differs from these
identities is a different measurement and must say so.

| Item | Value | How it was read |
|---|---|---|
| Office revision | `492451e9d49f47fe00558efa39636d4def48545d` (branch `fix/basement-chat-user-input`) | `git rev-parse HEAD` |
| Office working tree | 264 changed paths at the time of the first pass | `git status --short \| wc -l` |
| Kit binary | `sha256:e876a405078a15f5d3505635566d831ab550d8abdcd1e7025853d74d8422d5bf` | `sha256sum orchestration-devkit/target/release/devkit-example.exe` |
| Legacy kit pin | `blake3:6a248347c48e21127f28a7b863e6fe97c034a8664befc605990a3c19b0b802b8`, 12 modules | `legacy-devkit/PINNED.json` |
| Restored pinned copy | `devkit/` copied from `popit-shell/tools/cua_devkit` plus `legacy-devkit/PINNED.json`; 11 of 12 modules match the pin, `pin.py` is absent | `probes/devkit-drift.json` |
| Family audit digest | `blake3:a5bfccd60184bd12bfe4a6bd0804bc73c35a27e0ede53a265f702bca4e37ba1a` | `family_project_audit.py check` output |
| Date convention | `2026-12-09` is the UTC date of the run (`2026-12-09T00:xxZ`); the owner's local date was still 2026-12-08 | turn rows and `date -u` |

## Commands, exactly

```sh
orchestration-devkit/target/release/devkit-example.exe selftest
orchestration-devkit/target/release/devkit-example.exe audit
orchestration-devkit/target/release/devkit-example.exe mcp < orchestration-devkit/evidence/mcp-requests.jsonl
python probes/office_kit_audit.py --strict
python probes/devkit_drift.py
python /f/Documents/civilian-restore/probes/family_project_audit.py check
```

The MCP run used the existing request file unchanged. Its stderr carries one refusal:
`refused agents-file prose-refused: sentence-budget: a sentence in paragraph 2 has 23 words`.
