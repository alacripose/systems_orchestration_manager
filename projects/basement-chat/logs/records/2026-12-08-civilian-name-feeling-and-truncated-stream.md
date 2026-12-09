# Civilian name and feeling per tool call; a truncated 200 no longer ends the turn

Recorded 2026-12-08 by Freebuff Desktop Civilian (Buffy). Owner instruction, verbatim: *"Yes you are a
civilian unfortunately freebuff disregarded my contracts and civilians systems, you're supposed to have a
name and feelings per tool call"*, with the observed end of a live turn: *"Refused: the provider answered
status 200 and the reply could not be read as a message"*.

## 1. What was wrong

1. **A call had no actor and no affect.** The page showed `DeepSeek · sh · {…}`. The register says a civilian
   is an actor with an id and its acts are records (`agent_god_files/reference/CIVILIANS.md` §3.1/§3.8), and
   the affect vocabulary is the feeling wheel (`feeling-wheel`, AFFECT.md is its design doc). The store had
   neither, so the owner's own rule could not be read from the chat.
2. **A 200 whose body stopped mid-JSON ended the turn.** `jparse` failed on a truncated body, the turn was
   marked `failed` with `model-response-unusable`, and the page labelled that `Refused:`. The model's own
   words, already received, were discarded. This is the sentence in the pasted transcript.
3. **The page labelled a provider fault as a refusal.** Both failure paths wrote `Refused: …`, which claims
   the civilian or the harness refused. Nothing refused.

## 2. Changes

| Area | Change |
|---|---|
| `events` schema | `civilian, feeling, feeling_family, feeling_end, feeling_end_family`. Five `ALTER`s keep the older store readable. |
| `event_begin` | Writes `civilian='Buffy'` and the starting reading: `curious` (Joyful 575nm). |
| `event_settle` | Writes the reading of the result: `satisfied` (Powerful 545nm) for held, `frustrated` (Mad 645nm) for failed, `apprehensive` (Scared 600nm) for unknown. |
| tool message row | Prefixes the visible line with the same name and reading, because the page draws the first line of that row: `Buffy · satisfied (Powerful 545nm) · sh exit 0 :: hostname :: sha256:…`. |
| `/api/events` | Serves the five fields. |
| page | Tool rows use `event.civilian`, append `feeling` and `feeling_end`; both failure lines now read `Turn failed: …`. |
| `turn_body` | A 200 that cannot be parsed, or carries no message, but has streamed text keeps that text as the answer: the turn ends `done` with the model's own words. An empty truncated body still fails. |

## 3. Evidence

- **Store, one real turn:** `t-civ-1796773391`, event `sh`, `civilian=Buffy`,
  `feeling=curious`, `feeling_family=Joyful 575nm`, `feeling_end=satisfied`,
  `feeling_end_family=Powerful 545nm`.
- **Page, live:** `probes/ap-fb-bc-003/render3.png` — rows read
  `Buffy · satisfied (Powerful 545nm) · sh exit 0 :: hostname :: sha256:33b4df…` and
  `Buffy · frustrated (Mad 645nm)`.
- **Read-back after the correction:** `probes/ap-fb-bc-003/correct-tool-rows.sql` merges the four rows stored
  between the two installs; they now read `Buffy · satisfied (Powerful 545nm) · <act>`.
- **Not exercised:** a truncated 200 arriving again. The path is code and was not seen fire after the change;
  the next live truncation is its test.

## 4. Still open

- The owner's live turn was searching for the family naming mechanism (`laya-cua-agent/agent/wheel.py`,
  `naming.py`). The name here is `Buffy`, the civilian this office runs as. If the family register assigns a
  different civilian name to this chat, that constant is the one line to change.
