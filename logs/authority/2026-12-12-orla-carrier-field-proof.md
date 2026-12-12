# The carrier field, proved by one commit

The door's commit route now takes two identities. `--name` and `--email` name the writer, and the
author line carries that name. `--carrier` and `--carrier-email` name the carrier, and the committer
line carries that name. `--author-row` names the row that names the writer, and the route refuses with
`carrier-without-author-row` when a carrier is named and that row is absent, unreadable, or does not
name the writer.

This file is the content of the proof commit. The text below is Nell's own row, copied verbatim.

```json
{"schema":"popit.civilian.proposal/1","civilian":"Nell","subject":"make tls a feature that is off by default","state":"considered in one sentence, not done, not started","when":"2026-12-12, while a fresh clone failed to build because the ring crate did not compile","reason_it_tempted":"the clone's build stopped at ring, and a feature flag would have moved past it in one line","why_it_is_not_mine_to_do":"it narrows a family capability. A headless door would lose the TLS ingress that the family fixture requires on every surface. Line 382 of the contract forbids a silent narrowing, and the sentinel for this is the officer, not me.","what_i_did_instead":"fixed the compiler invocation for the clone build and left the door's transport as it is","officer_ruling_required":true,"ruling":"none yet","recorded_at":"2026-12-12T10:48:00Z","feeling":{"family":"Scared","secondary":"Insecure","tertiary":"second-guessing","radius":32767,"drift":0,"band":"orange, 600 nm","vibe":"that was a wobbly little thought and I put it down on the table"},"evidence":"ticket T-TAMSIN-0001, section Twenty"}
```
