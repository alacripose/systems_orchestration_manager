# ANSWER-SHAPE

One answer shape serves every JSON door route. The door points here from its selftest row `answer-shape-document-points` and from `src/answer_shape.rs`. The `answer-shape-route-*` rows walk every route and print one line per route.

## Shared keys: on every JSON door answer

| Key | Type | Meaning | Cost to a caller |
|---|---|---|---|
| `held` | boolean | True when the route answered and the act held. False when the route refused. | One branch every caller learns first. |
| `refusal` | string or null | Null on a held answer. The named refusal code on a refused answer. | One name to quote instead of parsing prose. |

## Text keys: added when an answer carries text

A text field can be `content`, `text`, `stdout`, `stderr`, `detail`, `body`, `listing` or `devices`. It can also be `human`, `claim`, `mark` or `message`. Row arrays count as text: `entries`, `hits`, `matches`, `rows`, `items`, `lives`, `projects`, `components`, `roles`.

| Key | Type | Meaning | Cost to a caller |
|---|---|---|---|
| `returned_bytes` | integer | Bytes of text returned in this answer. | Compare with `total_bytes` to see a cut. |
| `total_bytes` | integer | Bytes of the full text before any cut. | One number to know the whole size. |
| `truncated` | boolean | False when the answer is whole. True only on a paged or capped answer. | One branch to know if more exists. |
| `hint` | string | Human sentence naming the cut or stating the answer is whole. | Read only when a cut or a refusal needs direction. |

Fixed receipt helpers stay exempt from page and tail. They gain `held` and `refusal`. Where they carry text, they gain `returned_bytes`, `total_bytes`, `truncated: false` and the whole hint.

```text
answer returned whole; no next page.
```

Paged routes from the earlier capture shape keep their own page and tail shape. They carry the same four text keys.

## Rules the door keeps

1. Every JSON answer route carries `held` and `refusal`. No route answers with a bare `held` when it carries text.
2. A text-carrying answer with no text keys gains whole-answer keys at stdout. The shaper also adds those keys in the MCP tool call.
3. A refused answer carries `held: false` and a named `refusal`. Its text, when present, is whole.
4. Raw flags and non-answer utilities are not JSON answers. The list below names them.

## Answer routes (59 JSON answer routes)

```text
film launcher note judge audit browser device fetch
page record keygen prove-write write read list search
script program-refresh run reach lock-temp replace repo-check gate commit
sweep debian-read debian-run debian-write remove remove-tree desk remove-list
debian-store debian-publish rename index-add index-drop retire restore collab
lifestream drift life cua index-reset worktree push run-log
merge language endpoint ticket issue server scope agents-mark
register-digest status
```

## Non-answer utilities and transports (13 verbs)

`verify`, `selftest`, `stream`, `mcp`, `hash`, `envelope`, `contour`, `stack`, `stills`, `player`, `window`, `scan` and `claim-rename`.

These verbs do not emit a JSON door answer. `verify` and `selftest` print report text. `stream` and `mcp` serve protocols, and MCP tool answers pass through the shaper.

`hash` prints a digest. `envelope` prints a dual-signed proof object. `contour`, `stack` and `scan` print inspection text.

`stills` and `player` are surface utilities. `window` opens the interactive window. `claim-rename` prints a raw claim for signing and answers JSON only on refusal.

Raw `--raw` flags on `read` and `list` are explicit raw utilities. Their default answer carries the shape.

## Cost

The shared keys replace nothing a caller already had. A caller must ignore `refusal` when it is null. A caller must also ignore the four text keys on an answer that is not text.

The worktree ticket records the measured byte cost on a small answer.
