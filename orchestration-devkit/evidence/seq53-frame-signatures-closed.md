# seq 53 closed: a frame's signatures are now checked, not counted

`future_steps.md` named seq 53 as the second precondition for every other move. This closes it.

## The finding, verbatim from the ledger

    {"seq":53,"kind":"finding","code":"a-frame-cannot-be-verified-by-a-third-party","severity":"open",
     "detail":"a streamed frame carries two signatures but no signers, and Envelope::sign_demo generates two keys per
               frame and drops them in the same call, so the signatures prove nothing to a reader. ... the frame is not
               independently verifiable as built."}

Part of that had already been fixed before this session: `demo_keys` is now a process-lifetime `OnceLock` and
`demo_signers()` publishes the public keys, so a frame **does** carry `signers`. What had not been fixed is the half that
matters more.

## What was still wrong

`refuse_frame` — the function that decides whether a frame may be served — never verified anything. It counted:

    let present = frame.signatures.iter().filter(|sig| !sig.trim().is_empty()).collect();
    if present.len() < 2 { return Some("signature-absent"); }
    sorted.sort(); sorted.dedup();
    if sorted.len() < 2 { return Some("signature-not-dual"); }
    None

Two arbitrary hex strings passed every check. The frame carried real signatures over a real claim and the gate beside them compared string lengths. So a forged frame and an honest one were indistinguishable.

## The fix

The structural refusals stay first, and verification is added last:

    let claim = signed_claim(frame.sequence, &frame.digest, frame.started_ms, frame.expires_ms);
    let envelope = Envelope { claim: claim.clone(), digest: <bare blake3 hex>, ... };
    if verify(&envelope).is_err() { return Some("signature-invalid"); }

**What is signed is `signed_claim`, not the digest.**

The producer signs `frame\x1f{sequence}\x1f{digest}\x1f{started_ms}\x1f{expires_ms}`, which binds the frame's identity and lifetime to the body.

Verifying against the bare digest would accept a signature lifted from one frame onto another with a different sequence or a later deadline — a replay.

The same `signed_claim` builds the bytes on both sides so there is no second copy of the format.

**Order matters, and the first attempt got it wrong.** Verifying before counting returned `signature-invalid` for a frame
with one signature: true, but useless, because the caller is told its signature is bad when the fault is that it sent one. A
refusal is only worth its name if the name is the specific fault.

**The envelope's digest is bare hex, not `blake3:`-prefixed.**

`envelope::verify` recomputes `hex(blake3::hash(claim))` and compares directly.

So a prefixed value fails as `envelope-tampered` — which reads as "the bytes changed" when nothing had.

That is how the first version rejected a frame it had itself just signed.

## The fault underneath, which was the real one

The selftest's "good" frame was built like this:

    let good = Frame {
        signatures: vec!["aa11".into(), "bb22".into()],
        ...
    };
    rows.push(CheckRow {
        state: if refuse_frame(&good, now).is_none() { "held" } else { "REFUSED" },
        check: "a-fresh-dual-signed-frame-passes", ...
    });

**The fixture required a frame signed by nobody to pass.** So the row `a-fresh-dual-signed-frame-passes` held for a frame
whose signatures were two arbitrary hex strings — and it would have held forever, because the fixture and the checker agreed
with each other and disagreed with the format.

This is the third time this session that a fixture encoded the fault it was meant to catch.

The synthetic shape writer authored `MoveTo` as a delta and endorsed the additive reader.

The colour-count comparison used a grid that could not see the difference.

Now this.

**A test whose fixture is built from the same wrong assumption as the code cannot see the bug, and it will pass for years.**

The fixture is now produced through the same `signed_frame` the server uses. So the selftest proves the producer and the verifier agree.

## Two rows added that only real verification can pass

    held  a-signature-lifted-from-another-frame-is-refused   Some("signature-invalid")
    held  a-signature-shaped-string-is-not-a-signature       Some("signature-invalid")

The first transplants a correctly-formed signature from a frame with a different deadline — signed by the right keys, over the wrong claim.

The second uses exactly the strings the old fixture called good.

Both would have been accepted by the counting gate.

And neither can be refused by anything but a real check.

## Verified

    127/127 held

up from 122 before seq 32, and 125 after it. Both preconditions named in `future_steps.md` are now closed.

## What this does not close

**The transport is still plain loopback, not TLS.**

The selftest row `the-transport-reports-what-it-actually-is` states it in the report rather than hiding it: *"plain-loopback, not tls: frames are signed but the channel is not encrypted"*.

Frames can now be verified by a third party, which is what seq 53 asked for;

a peer can still observe the traffic.

That is a separate gate and it stays open.