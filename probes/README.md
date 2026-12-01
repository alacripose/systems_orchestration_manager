# probes — systems_orchestration_manager

Kept probe scripts. Nothing here is a result on its own; each script prints what it measured.

| File | What it reads | Why it exists |
|---|---|---|
| `freebuff_store_probe.py` | Every `~/.config/freebuff-desktop/projects/*/desktop-v2.db`, read-only | Counts messages/threads and the newest message timestamp per store, so a claim about "buffy's current session" names a store that actually holds messages. |
| `freebuff_keyword_search.py` | Same stores, substring search over `messages.parts_json` | Finds a topic across every project store. Set `FB_KW` in the environment. |
| `screenshot_ocr.ps1` | The newest PNGs in `%USERPROFILE%\Pictures\Screenshots`, through `Windows.Media.Ocr` | Reads the owner's screenshots as text without an image tool call, so a turn is not failed by a model that refuses image input. |
| `asar_list.js` | One directory or file inside `F:\deepseek\resources\app.asar` | Lists what the packaged harness actually ships. Native `ls`, `glob` and ripgrep cannot traverse an ASAR; this runs the installed Electron with `ELECTRON_RUN_AS_NODE=1`. |
| `asar_grep.js` | A bounded literal search over the same archive | Finds the shipped code behind a harness behaviour instead of guessing at it. Skips files above the byte cap it is given. |
| `asar_js.js` | Runs another script file against the archive | Keeps command-line quoting out of the reads. |

The two SQLite probes open with `mode=ro` and write nothing into the Freebuff profile.
The OCR probe opens screenshots read-only and uploads nothing.

## 2026-12-01 — the `tool_addition` turn failures

The failure the owner photographed: every turn died with

```
Invalid request: unknown content block type: 'tool_addition'
```

and the harness showed `Tools updated · N added` immediately before it. That is not buffy
adding a blocked tool. It is the model route being told to expect mid-conversation tool
changes and the endpoint refusing them.

**The mechanism, from the installed build** (`app.asar`, `dsh-llm-deepseek`):

- `src/translate.ts` only decodes `text`, `thinking` and `tool_use` response blocks. Nothing
  there produces `tool_addition`.
- `src/serialize.ts:91-101` does: a `developer` message carrying a `tool-addition` block is
  serialized as `{ type: 'tool_addition', tool: { type: 'tool_reference', name } }`, and
  `:2294` (lib) adds the `mid-conversation-tool-changes-…` beta header whenever one is present.
- `dsh-llm/src/content.ts:439` `projectToolUpdates` emits those developer blocks *only* when
  the resolved route declares `toolUpdate`. With the field absent it takes the
  `toolUpdate === undefined` branch, strips developer messages and declares the complete tool
  list on every request (`withoutDeveloperMessages`, line 377).
- So the trigger is configuration, and it was one line in
  `~/.dsh/profiles/desktop/cordis.patch.yml`: `toolUpdate: addition-only` on the
  `deepseek/deepseek-v4.1-flash-1017-free` entry. The `tokenrouter` endpoint is a
  Messages-compatible proxy that does not implement that beta block.

**The fix, applied 2026-12-01 13:31 local:** that line is removed and replaced by a comment
saying why. `systemPromptUpdate: in-history` stays, because system snapshots are plain
`system` messages the endpoint already accepts. Digest before
`sha256:721f3de4accd0af9765bc78f223b693f77f235b907e9f0ccf100e8175a8b4f3f`, after
`sha256:957dc16b9923aa390fb3b5aaad14df2460331062c01609b1e37d6bf22a41ecfa`. `hmr` is in the
base bundle, so the profile reloads the patch without a restart; a turn that still fails
after a *new* session means the reload did not take and the app needs restarting.

**What this does not claim:** no turn has yet been run against the changed route from this
session, because this session is already carrying the poisoned history of the turn it is in.
The first clean turn after the reload is the measurement.

**The other half of the owner's report.** The same screenshots show the command that kept
recurring:

```
pwsh{"command": "cd F:\Documents\popit-shell; "===== voice_frames.py ====="; Get-Content -Raw ..."}
```

that is not a tool call, it is the *text* of one, and it was being pasted into the chat by the
steer/edit path. `tools/cua_devkit` in `popit-shell` already names this exact failure
(`tool-call-leaked-json`, `tool-call-stray-brace`, and `context.guard_command` refusing a
frame or interpreter one-liner inside a command) and `README.md` says the kit cannot change how
an outer harness renders its own blocks. So: the `tool_addition` failure is fixed here, and the
leaked-call-text failure needs the harness to call the kit rather than scrape.
