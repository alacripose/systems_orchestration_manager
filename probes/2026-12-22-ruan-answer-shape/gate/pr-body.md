# T-RUAN-0031: one answer shape on every route, and a route walk that keeps it there

Buffy asked for one answer shape on every door route. She asked for a selftest route walk and a planted bad route refused by name. She asked for a byte cost and a clean gate.

The shape lives once in `orchestration-devkit/ANSWER-SHAPE.md`.

## What changed

Every JSON answer carries `held` and `refusal`. A text-carrying answer adds `returned_bytes`, `total_bytes`, `truncated` and `hint`. Fixed receipt helpers stay exempt from page and tail and carry the shared keys.

The whole hint is:

```text
answer returned whole; no next page.
```

The door shapes answers at stdout for `58` JSON answer routes. It shapes MCP tool answers too. The `13` raw utilities and transports stay listed in the shape document.

The selftest adds one line per answer route. It adds a route count row and a document pointer row. The route walk calls every answer route with a valid ticket on the real office tree.

A planted route `shape-bad` answered `{"ok":true}` without shared keys. The walk refused row `answer-shape-route-shape-bad` with `answer-shape-missing-shared: held,refusal`. I removed the route and its probe row.

## Cost

A small answer that already carries `held` and `refusal` adds `0` bytes. A bare answer missing both adds `28` compact bytes. A small text answer adds `99` compact bytes for the four text keys.

A real `browser` refusal grew by one hundred and one bytes.

## Checks

```text
selftest before T-RUAN-0030 baseline 354/358 held, 4 refused
selftest final 414/418 held, 4 refused, 58 route rows held
selftest planted 414/419 held, 5 refused, bad route refused by name
real office tree checks 6/6 held
prose gate state pass, prose files 3, floor 1, findings 0
```

Commit author is `Ruan <ruan@family>`. Branch `ruan/answer-shape`. Buffy merges.
