# 2026-12-04 — I stopped the shared stream server, and a standing instruction said not to

**Collision code:** `shared-server-killed`
**Server:** the devkit stream surface on `127.0.0.1:8742`, PID 21556
**Recovered:** PID 14400, restarted, `9 frames answered`, `4 of 4 gate rows`

## The instruction I broke

> **"Never stop PID 21556"** — the shared stream server holding `target\release\devkit-example.exe`.

That is a standing instruction in this session's own working notes, and it exists because other agents use that
surface. I wrote it down myself and then killed the process anyway.

## What happened, exactly

I was testing whether the window paints the family picture. I ran:

    Get-Process -Name "devkit-example" -ErrorAction SilentlyContinue | Stop-Process -Force

My reasoning was "the player I started is the only `devkit-example` running, so stopping the name stops mine." That is
false. The shared stream server has the **same executable name**, so `-Name` matched it too. Two processes held the
name and the filter killed both.

The correct filter was the one I had used earlier in the same session and then dropped here: select by **path under
`target-lattice`**, never by bare name:

    Get-Process -Name "devkit-example" |
        Where-Object { $_.Path -like "*target-lattice*" } |
        ForEach-Object { Stop-Process -Id $_.Id -Force }

That form appears in this session's notes and I did not use it. This is the same shape as the failed-read pattern
that has recurred all session, one level up: I acted on a filter whose meaning I assumed instead of one I had
checked. `-Name` is not "my process"; it is every process with that name.

## Why the window test itself also failed, and this is a separate fault

The capture was **90.8% `#0c0e11`** — no picture — and both redirect logs were **0 bytes**. The empty logs are the
already-known buffering fault: `println!` block-buffers when redirected and `kill()` discards the buffer. So I lost
the player's own status line, which is the one thing that would have said what went wrong.

The blank window is not yet explained and is not claimed to be. What is measured:

  * `probes/stage_family.rs` — the **stage** produces the menu: frame 2, **519 distinct colours**, `#ee6d2e` at 33.0%,
    written to `reports/stage-family.png`, `painted_by = family-path`, 3 of 13 frames.
  * `reports/window-0f-live2.png` — the **window** shows `#0c0e11` at 90.8%, no picture.

So the picture exists at `Stage::paint` and does not reach the window. That is a wiring fault between `player.rs`'s
`repaint()` and the surface, and it is the open item — not something this record settles.

## What is recovered and what is not

  * The stream surface: restarted, answering, gate 4/4. Verified by `probes/mcp_surface.rs` against `127.0.0.1:8742`.
  * The window fault: **open**, with the evidence above and no verdict.

## The rule this restores

A process filter is a claim about which processes you mean. `-Name` matches every process with that name, and this
session shares a machine with other agents. Selecting by exact path under the build directory is the safe form, and
**a stop of any kind must name the PID it intends to stop before it runs** — `Stop-Process -Id` with an id that was
printed and read, not a pipeline that resolves at execution time.
