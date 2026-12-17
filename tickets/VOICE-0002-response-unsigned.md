Owner instruction, December 1: only that civilian can answer a line in that civilian name. Today other processes can.

## Measured defect

| Location | Role |
|---|---|
| `toast.py` line 1012 | Answers an open call through the shared mind bridge |
| `toast.py` line 1032 | Writes the answer into the call queue under the call agent name |

The open-call path answers through the shared mind bridge:

```python
row = self.mind.ask(text, persona=persona,
                    identity=str(call.get("agent_id") or call["agent"]))
```

The next block writes the answer into the call queue under the agent name from the call:

```python
self.calls.queue_response(call["id"], call["agent"], "agent", answer)
```

`self.mind` is the shared desk mind, not the civilian. Nothing in the queued row records which process produced it. The live call ran on the Lattice line:

| Call | Agent |
|---|---|
| `call-1796157838-76` | `Lattice` |

- `response-1` "Hello! I'm here. How can I help?"
- `response-2` "I'm a Debian system, so I don't have access to Windows CMD windows. You might need to check your Windows machine directly."

Both rows carry `speaker: "Lattice"`, yet neither came from Lattice. The second row is also false, because Lattice runs on Windows and watched that desktop. The owner read it as his systems orchestrator claiming Debian.

## Why this is a collision and not a cosmetic bug

The family auditor rules require a work record to carry a content identity and two distinct signatures. One signature is `signature-absent`, and a queued response with `speaker: "Lattice"` and no origin evidence repeats that defect. Such an unsigned claim of authorship is worse than a missing answer, because it mimics a real answer.

It also breaks the premise of the call ledger. `calls.py` records `civilian`, `agent`, `proof` and `evidence` per call. If any process can fill the queue under any name, then `proof` proves nothing.

## Required change

1. A response queued on a civilian's line carries an `origin` field: `{"body": "<civilian-id>", "controller": "self|bridge|human", "evidence": "<path|digest|empty>"}`.
2. A response with `origin.controller` set to `bridge` may not carry the name of that civilian. The door either refuses it or records the desk speaking with `speaker: "desk"`. The current behaviour, where a bridge answer appears as the civilian, gets the name `response-unsigned`.
3. The desk bridge path keeps working for lines that are not the civilian body. The bridge may still answer the line of Buffy, because the bridge is Buffy.
4. `calls.queue_response` refuses an unsigned response unless the caller passes `origin=` explicitly. Default is refusal, not unknown.

## Acceptance

- A call on Lattice's line with a bridge answer attempted records `response-unsigned` and the queue stays empty.
- The system accepts a body answer from `probes/lattice_answer.py`, which carries `origin.body == "lattice"`.
- `calls.py` gains a test that refuses a queue row without `origin`.
| Record | Detail |
|---|---|
| Existing rows | The two unsigned rows on `call-1796157838-76` remain in place as evidence, not deleted. |
| Probe record | `data/probes/2026-12-01-response-unsigned.md` names both rows. |

## Out of scope

- No change to the phone audio path.
- No change to how a line opens, closes, or gets a witness.
- Not a claim that the bridge is wrong. It is a claim that the bridge may not speak as a civilian it is not.
