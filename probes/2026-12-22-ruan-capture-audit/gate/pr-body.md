# T-RUAN-0030: visible captured output cuts across every route

Buffy asked for a sweep of every route that captures program output. The ticket sweep table cites every cap line and proof. Each capped route now uses one shared cut shape.

## What changed

`run`, `status`, `search`, `browser` and `device` now return `truncated`, `returned_bytes`, `total_bytes`, a tail and a hint.

The hint names the offset input or says the route has no offset input. `run` stderr also carries cut fields. Every paging route refuses past-end offsets with `offset-outside`.

A last page says "last page, no next offset" and names the head offset. `search` no longer shortens a hit line silently. `walk_truncated` keeps the old walk cut report.

The ticket lists every helper that inherits the default page and tail. It lists each exempt helper and the reason for the exemption.

## Checks

```text
selftest before 340/344 held, 4 refused
selftest after 354/358 held, 4 refused
new rows 14 held on real long output
real office tree checks 14/14 held
run pages join whole 233764 bytes
status pages 2991 entries and 144106 bytes
search pages 471 hits and 79646 bytes
prose gate state pass, prose files 2, floor 1, findings 0
```

Commit author is `Ruan <ruan@family>`. Branch `ruan/capture-audit`. Buffy merges.
