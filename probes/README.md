# probes: `systems_orchestration_manager`

Kept probe scripts. Nothing here is a result on its own. Each script prints what it measured.

| File | What it reads | Why it exists |
|---|---|---|
| `freebuff_store_probe.py` | Every `~/.config/freebuff-desktop/projects/*/desktop-v2.db`, read-only | Counts messages and threads and the newest message timestamp per store. A claim about "buffy's current session" then names a store that holds messages. |
| `freebuff_keyword_search.py` | Same stores, substring search over `messages.parts_json` | Finds a topic across every project store. Set `FB_KW` in the environment. |
| `screenshot_ocr.ps1` | The newest PNGs in `%USERPROFILE%\Pictures\Screenshots`, through `Windows.Media.Ocr` | Reads the owner's screenshots as text without an image tool call. A turn then does not fail when a model refuses image input. |
| `asar_list.js` | One directory or file inside `F:\deepseek\resources\app.asar` | Lists what the packaged runner ships. Native `ls`, `glob` and ripgrep cannot traverse an ASAR. This script runs the installed Electron with `ELECTRON_RUN_AS_NODE=1`. |
| `asar_grep.js` | A bounded literal search over the same archive | Finds the shipped code behind a runner behaviour instead of guessing at it. It skips any file above the byte cap it receives. |
| `asar_js.js` | Runs another script file against the archive | Keeps command-line quoting out of the reads. |

The two SQLite probes open with `mode=ro` and write nothing into the Freebuff profile. The OCR probe opens screenshots read-only and uploads nothing.

## 2026-12-01: the `tool_addition` turn failures

The failure the owner photographed: every turn died with

```
Invalid request: unknown content block type: 'tool_addition'
```

and the runner showed `Tools updated · N added` immediately before it. That is not buffy adding a blocked tool. It is the model route being told to expect mid-conversation tool changes and the endpoint refusing them.

**The mechanism, from the installed build** (`app.asar`, `dsh-llm-deepseek`):

| Where | What it does |
|---|---|
| `src/translate.ts` | It only decodes `text`, `thinking` and `tool_use` response blocks. Nothing there produces `tool_addition`. |
| `src/serialize.ts:91-101` | A `developer` message carrying a `tool-addition` block serializes as `{ type: 'tool_addition', tool: { type: 'tool_reference', name } }`. The `:2294` library code adds the `mid-conversation-tool-changes-…` beta header whenever one is present. |
| `dsh-llm/src/content.ts:439` | `projectToolUpdates` emits those developer blocks *only* when the resolved route declares `toolUpdate`. With the field absent it takes the `toolUpdate === undefined` branch. |
| Helper at line 377 | That branch strips developer messages and declares the complete tool list on every request. The helper `withoutDeveloperMessages` sits at line 377. |
| `~/.dsh/profiles/desktop/cordis.patch.yml` | The trigger is configuration, and one line carried it. The line sets `toolUpdate: addition-only` on the `deepseek/deepseek-v4.1-flash-1017-free` entry. |
| `tokenrouter` endpoint | It is a Messages-compatible proxy that does not implement that beta block. |

**The fix landed on the same day.** The patch removes that line and replaces it with a comment saying why.

| Field | Value |
|---|---|
| Applied | 2026-12-01 13:31 local |
| Stays | `systemPromptUpdate: in-history` |
| Why it stays | system snapshots are plain `system` messages the endpoint already accepts |
| Digest before | `sha256:721f3de4accd0af9765bc78f223b693f77f235b907e9f0ccf100e8175a8b4f3f` |
| Digest after | `sha256:957dc16b9923aa390fb3b5aaad14df2460331062c01609b1e37d6bf22a41ecfa` |
| Reload | `hmr` sits in the base bundle, so the profile reloads the patch without a restart |
| Restart sign | a turn that still fails after a new session means the reload did not take. The app then needs a restart. |

**What this does not claim:** no turn has yet run against the changed route from this session. This session already carries the poisoned history of its current turn. The first clean turn after the reload is the measurement.

**The other half of the owner's report.** The same screenshots show the command that kept recurring:

```
pwsh{"command": "cd F:\Documents\popit-shell; "===== voice_frames.py ====="; Get-Content -Raw ..."}
```

That line is not a tool call. It is the *text* of one, pasted into the chat by the steer/edit path. The `tools/cua_devkit` in `popit-shell` already names this exact failure.

The kit names `tool-call-leaked-json` and `tool-call-stray-brace`. It also names `context.guard_command`, which refuses a frame or interpreter one-liner inside a command. Its `README.md` says the kit cannot change how an outer runner renders its own blocks.

So this change fixes the `tool_addition` failure here. The leaked-call-text failure needs the runner to call the kit rather than scrape.
