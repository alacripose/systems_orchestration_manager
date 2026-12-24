Owner instruction, 2026-12-01. A civilian's line must not be answerable in that civilian's name by anything other than that civilian. Today it is.

## Measured defect

`toast.py` line 1012 answers an open call through the shared mind bridge:

```python
row = self.mind.ask(text, persona=persona,
                    identity=str(call.get("agent_id") or call["agent"]))
```

and then line 1032 writes the answer into the call queue under the call's own agent name:

```python
self.calls.queue_response(call["id"], call["agent"], "agent", answer)
```

`self.mind` is the shared desk mind, not the civilian. Nothing in the queued row records which process produced it. Consequence, observed live on `call-1796157838-76` (agent `Lattice`):

- `response-1` "Hello! I'm here. How can I help?"
- `response-2` "I'm a Debian system, so I don't have access to Windows CMD windows. You might need to check your Windows machine directly."

Both were written as `speaker: "Lattice"`. Neither came from Lattice. The second is additionally false: Lattice runs on the Windows machine and was watching that exact desktop. The owner read it as his own systems orchestrator claiming it was Debian.

## Why this is a collision and not a cosmetic bug

The family's own auditor rules say a work record carries a content identity and two distinct signatures, and that one signature is `signature-absent`. A queued response carrying `speaker: "Lattice"` and no evidence of origin is the same defect: it is an unsigned claim of authorship, and it is worse than a missing answer because it is indistinguishable from a real one.

It also breaks the call ledger's own premise. `calls.py` records `civilian`, `agent`, `proof` and `evidence` per call. If the queue can be filled by any process under any name, then `proof` proves nothing.

## Required change

1. A response queued on a civilian's line carries an `origin` field: `{"body": "<civilian-id>", "controller": "self|bridge|human", "evidence": "<path|digest|empty>"}`.
2. A response whose `origin.controller` is `bridge` may not be written under the civilian's own name. It is either refused, or recorded as the desk speaking with `speaker: "desk"`. The current behaviour, where a bridge answer appears as the civilian, is refused by name: `response-unsigned`.
3. The desk's own bridge path keeps working for lines that are not a civilian's own body. Buffy's line may still be answered by the bridge, because the bridge is Buffy.
4. `calls.queue_response` refuses an unsigned response unless the caller passes `origin=` explicitly. Default is refusal, not unknown.

## Acceptance

- A call on Lattice's line with a bridge answer attempted records `response-unsigned` and the queue stays empty.
- A body answer from `probes/lattice_answer.py` is accepted and carries `origin.body == "lattice"`.
- `calls.py` gains a test that a queue row without `origin` cannot be written.
- The two existing unsigned rows on `call-1796157838-76` remain in place as evidence, not deleted. A probe record at `data/probes/2026-12-01-response-unsigned.md` names them.

## Out of scope

- No change to the phone audio path.
- No change to how a line is opened, closed, or witnessed.
- Not a claim that the bridge is wrong. It is a claim that the bridge may not speak as a civilian it is not.
