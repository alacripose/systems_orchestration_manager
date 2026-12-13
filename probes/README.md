# probes: the kept instruments

Each script here prints what it measured. No script is a result on its own.

| File | What it reads | Why it exists |
|---|---|---|
| `freebuff_store_probe.py` | Every desktop store under the freebuff config folder, read-only | It counts messages and threads per store. A claim about a session then names a store that holds messages. |
| `freebuff_keyword_search.py` | The same stores, with a substring search over the stored message parts | It finds a topic across every project store. Set the keyword first. |
| `screenshot_ocr.ps1` | The newest screenshots in the owner's Pictures folder, through the Windows OCR engine | It reads a screenshot as text. A turn then needs no image call. |
| `asar_list.js` | One path inside the packaged app archive | It lists what the package ships. Normal file tools cannot walk an archive. |
| `asar_grep.js` | A literal search over that archive, with a byte cap | It finds the shipped code behind a behaviour. It guesses nothing. |
| `asar_js.js` | Another script, run against the archive | It keeps quoting out of the reads. |

The two store probes open read-only. They write nothing into the profile.
The screenshot probe reads files and uploads nothing.

## 2026-12-01: the turn that failed on tool addition

The owner photographed a turn that died with this line:

```
Invalid request: unknown content block type: 'tool_addition'
```

The window showed a tools updated note right before the failure, and Buffy added no tool. The route expected mid conversation tool changes, and the endpoint refused them.

### The mechanism, read from the installed build

- The translate step decodes three response blocks: text, thinking and tool use. It never makes a tool addition block.
- The serializer does, and the library adds a beta header whenever one appears.
- The content module emits those developer blocks only when the route declares a tool update field. With the field absent it strips developer messages, and then declares the full tool list on every request.
- So configuration caused this. One line carried it: a tool update setting on the deepseek entry in the desktop profile patch.
- The tokenrouter endpoint is a messages proxy. It does not implement that beta block.

### The fix, applied on the same day

That line is gone, and a comment now says why.

The system prompt update setting stays, because the endpoint accepts a plain system message.
The file digest went from `sha256:721f3de4accd0af9765bc78f223b693f77f235b907e9f0ccf100e8175a8b4f3f` to `sha256:957dc16b9923aa390fb3b5aaad14df2460331062c01609b1e37d6bf22a41ecfa`.
A hot reload carries the patch, because the base bundle holds it.

A turn that still fails after a new session means the reload missed. The app then needs a restart.

### What this does not claim

No turn has run against the changed route yet. This session carries the history of the turn it sits in. The first clean turn after the reload is the measurement.

### The other half of the report

The same screenshots show a command that kept coming back. It is not a call. It is the text of one, pasted into the chat by the steer path.

The kit in the popit shell tools folder already names this failure. It refuses a frame or an interpreter one liner inside a command. Its README says the kit cannot change how an outer runner draws its own blocks.

So this fixes the tool addition failure here. The pasted call text needs the runner to call the kit.
