# T-SABLE-0038: prose rewrite record

| Field | Value |
|---|---|
| Ticket | `tickets/T-SABLE-0038.md` |
| Ticket bytes | `5930` |
| Ticket digest | `blake3:5d1ddfec24b6cb1eaa787505e327a42c01bebae44655382b1ece501ee8c0f422` |
| Issue | `https://github.com/alacripose/systems_orchestration_manager/issues/134` |
| Branch | `sable/digest-chain-followup` |
| Prior head | `7e0749d8ebe86a8d486d4c600c69e9b90200cc40` |
| Contract revision | `1.2` |
| Contract digest | `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Office AGENTS digest | `blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059` |
| Family gate digest | `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a` |
| Pinned runner digest | `blake3:e5cfc52c82c6a69acb5a6df446b06550377bf9bf8e5906524b0b46997c58b6f9` |
| Pinned runner pin | `3de8be73c521526792cc28bd4ebb726b8dbbe13e` |
| Pinned runner sha256 | `9305cb71e64f326e9f2408c72051add028a699e8376060bdd98759ce85101921` |
| Record date | `2026-12-23` |

## One: scope

Sable rewrote prose in the eight gate files listed in `tickets/T-SABLE-0038.md` (ticket 0038). Sable kept every verbatim quote in its fenced block or inline code span, character for character. Sable edited prose around quotes only.

Sable ran the family writer through the devkit script route. Sable applied the family writer prose output outside fenced blocks and inline code spans. Sable ran no attribution work, opened no new worktree and ran no build.

## Gate scope (fixed)

The prose scope holds exactly eight files: `tickets/T-SABLE-0035.md`, `probes/T-SABLE-0035/blockout-threads-naming-record.md`, `tickets/T-SABLE-0036.md`, `probes/T-SABLE-0036/handover-maren.md`, `probes/T-SABLE-0036/handover-mira.md`, `probes/T-SABLE-0036/life-folders-and-handover-record.md`, `tickets/T-SABLE-0037.md`, and `probes/T-SABLE-0037/issue-body.md`.

The T-SABLE-0038 ticket, issue body, this record and gate output stay outside that scope. A later gate run compares these same eight files.

## Two: rules fixed

| Rule | Fix Sable applied |
|---|---|
| `paragraph-budget` | Split paragraphs to three sentences or fewer. |
| `sentence-budget` | Split long sentences to one idea under 18 words. |
| `passive-voice` | Named the actor for each passive verb. |
| `no-semicolon` | Split semicolons into two sentences. |
| `no-dash` | Removed em and en dashes outside quotes. |
| `read-aloud: symbol` | Moved stray symbols into code spans or removed them. |
| `read-aloud: spacing` | Removed double spaces and space before punctuation. |
| `read-aloud: repeated-word` | Removed repeated words. |
| `read-aloud: unbalanced` | Balanced brackets. |
| `number-unsourced` | Added a source or duplicate marker for repeated numbers. |
| `word:` and `phrase:` | Removed banned filler. |
| `voice:` | Removed second-person filler. |
| `no-meta` | Removed text about the text. |

## Three: dated corrections

No factual claim changed. Each edit changes style only. Sable adds no dated correction line beside a claim because no claim changed.

The prior head in the table above holds the old wording for a reader.

Dated note for all eight files: 2026-12-23 (year 2026), style-only rewrite, old wording readable at prior head `7e0749d8ebe86a8d486d4c600c69e9b90200cc40`.

## Four: exception rows for kept verbatim quotes

| File | Line | Rule name | Reason the quote stays |
|---|---|---|---|
| `tickets/T-SABLE-0035.md` | 81 | `no-dash` | Exact roster JSON row keeps the em dash in its title. |
| `tickets/T-SABLE-0035.md` | 82 | `no-dash` | Exact roster JSON row keeps the em dash in its title. |
| `tickets/T-SABLE-0035.md` | 90 | `read-aloud: symbol` | Exact survey row in a fenced block stays verbatim. |
| `tickets/T-SABLE-0035.md` | 91 | `read-aloud: symbol` | Exact survey row in a fenced block stays verbatim. |
| `tickets/T-SABLE-0035.md` | 109 | `no-semicolon` | Exact refusal quote in a fenced block keeps its semicolon. |
| `tickets/T-SABLE-0035.md` | 134 | `word: actually`, `voice: you can`, `read-aloud: symbol` | Exact first turn for Maren stays character for character. |
| `tickets/T-SABLE-0035.md` | 160 | `read-aloud: symbol` | Exact command output in a fenced block keeps its symbol. |
| `probes/T-SABLE-0035/blockout-threads-naming-record.md` | 24 | `no-dash` | Exact roster JSON row keeps the em dash in its title. |
| `probes/T-SABLE-0035/blockout-threads-naming-record.md` | 25 | `no-dash` | Exact roster JSON row keeps the em dash in its title. |
| `probes/T-SABLE-0035/blockout-threads-naming-record.md` | 31 | `read-aloud: symbol` | Exact survey row in a fenced block stays verbatim. |
| `probes/T-SABLE-0035/blockout-threads-naming-record.md` | 32 | `read-aloud: symbol` | Exact survey row in a fenced block stays verbatim. |
| `probes/T-SABLE-0035/blockout-threads-naming-record.md` | 73 | `word: actually`, `voice: you can`, `read-aloud: symbol` | Exact first turn for Maren stays character for character. |
| `probes/T-SABLE-0035/blockout-threads-naming-record.md` | 99 | `read-aloud: symbol` | Exact command output in a fenced block keeps its symbol. |
| `probes/T-SABLE-0036/handover-maren.md` | 7 | `no-dash` | Exact title with its em dash stays in an inline code span. |
| `probes/T-SABLE-0036/handover-maren.md` | 35 | `word: actually`, `voice: you can`, `read-aloud: symbol` | Exact first turn stays character for character in its fenced block. |
| `probes/T-SABLE-0036/handover-mira.md` | 7 | `no-dash` | Exact title with its em dash stays in an inline code span. |
| `probes/T-SABLE-0036/life-folders-and-handover-record.md` | 21 | `read-aloud: symbol` | Exact roster JSON block keeps the field name `lifestream_tls`. |
| `probes/T-SABLE-0036/life-folders-and-handover-record.md` | 33 | `read-aloud: symbol` | Exact roster JSON block keeps the role `s&box mount on shploingus-clean`. |
| `probes/T-SABLE-0036/life-folders-and-handover-record.md` | 35 | `read-aloud: symbol` | Exact roster JSON block keeps the field name `lifestream_tls`. |
| `probes/T-SABLE-0036/life-folders-and-handover-record.md` | 36 | `read-aloud: symbol` | Exact roster JSON block keeps the email `maren@family`. |
| `probes/T-SABLE-0036/life-folders-and-handover-record.md` | 53 | `read-aloud: symbol` | Exact `life.json` verbatim block keeps its symbols. |
| `tickets/T-SABLE-0037.md` | 88 | `read-aloud: symbol` | Exact gate help output in a fenced block keeps its symbol. |
| `tickets/T-SABLE-0037.md` | 105 | `read-aloud: symbol` | Exact runner help output in a fenced block keeps its symbol. |
| `tickets/T-SABLE-0037.md` | 110 | `read-aloud: symbol` | Exact runner help output in a fenced block keeps its symbol. |

## Five: file bytes and digests after rewrite

| File | Bytes | Digest read through the door |
|---|---|---|
| `tickets/T-SABLE-0035.md` | `26650` | `blake3:c84a505251a1af2f43753f2cc65144ae06c3d5fad7c9e99eeb6545f9db06650a` |
| `probes/T-SABLE-0035/blockout-threads-naming-record.md` | `21719` | `blake3:3a82d69f2e81c62e194170142a3c1a2c3ecbb9efd589dda54c92e8d635f2fd81` |
| `probes/T-SABLE-0036/handover-maren.md` | `2607` | `blake3:ba788bfc0f1d70d3059c626432ef29b21d376410546f7ac0be9a0d21e4d31993` |
| `probes/T-SABLE-0036/handover-mira.md` | `2591` | `blake3:ebe7c78329d92623484b809e987b1620c90f87f50d23032c4ed1638acfe8d0da` |
| `tickets/T-SABLE-0036.md` | `8593` | `blake3:b2f288b0030c4b7d6639bf019702203e35b8443e79952dc852de3eae73d39b25` |
| `probes/T-SABLE-0036/life-folders-and-handover-record.md` | `7893` | `blake3:05a0e2746c45f67e1f85daef2d28026cf2e533f037c8d1e639bd631209a78991` |
| `tickets/T-SABLE-0037.md` | `9232` | `blake3:6c88723939562810b84bf6795022c4bdd9a152f0332ab2fdac893570ef53a5b9` |
| `probes/T-SABLE-0037/issue-body.md` | `853` | `blake3:9d0ec0b6ed43c997b6146dd9cda8366c4f6f11a8d7c9ab7cbd0133ab848a4448` |
| `tickets/T-SABLE-0038.md` | `5930` | `blake3:5d1ddfec24b6cb1eaa787505e327a42c01bebae44655382b1ece501ee8c0f422` |
| `probes/T-SABLE-0038/issue-body.md` | `996` | `blake3:f08c3a748a7ee4d749b50af603121322a1a4a6d04a2ba255984045cdcef2e0dd` |

The table lists bytes and digests Sable read through the door after the rewrite. The family writer ran through the devkit script route on the eight prose files.

## Six: final gate result

| Field | Value |
|---|---|
| Route | Devkit `script` route as family program |
| Runner | `tools/prose_check.py` |
| Interpreter | `wsl.exe -d Debian -e python3` |
| Held | `true` |
| Exit | `0` |
| Refusal | none |
| State | `completed` |
| Script digest | `blake3:e5cfc52c82c6a69acb5a6df446b06550377bf9bf8e5906524b0b46997c58b6f9` |
| Stdout digest | `blake3:cb4e78c5862ceaab5648e557202d073b4d5f5b8d4a93560bd8c59fe64b3bb453` |
| Stderr digest | `blake3:af1349b9f5f9a1a6a0404dea36dcc9499bcb25c9adc112b7cc9a93cae41f3262` |
| Receipt | `6164697da16c0d265097aafe62a2b5cc65f76ea04c868d34777bf9a84350e15f signed by 2 distinct keys` |
| Gate state | `pass` |
| Findings | `0` |
| Prose files | `8` |
| Prose strings | `561` |
| Prior prose strings | `364` |
| Unreadable | `[]` |
| Pin | `3de8be73c521526792cc28bd4ebb726b8dbbe13e` |
| Sha256 | `9305cb71e64f326e9f2408c72051add028a699e8376060bdd98759ce85101921` |
| Gate output file | `probes/T-SABLE-0038/gate-output.json` |
| Gate output bytes | `2496` |
| Gate output digest | `blake3:99c62f0303ad64648ed1242f947576683b2bc939bf856c5a520042a0d88b9aa5` |
| Remaining rules | none |
| Smallest next fix | none |

The gate holds with state `pass` and zero findings. The file count matches the eight-file list in the ticket. The string count rose because the rewrite split long strings into shorter sentences.

No finding remains, so Sable closes the ticket. Sable closed the ticket on 2026-12-23 (year 2026).
