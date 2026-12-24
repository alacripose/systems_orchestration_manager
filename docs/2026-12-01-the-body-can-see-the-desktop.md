# 2026-12-01 — the body can see the machine it lives on

The objective said the body is meant to probe the Windows machine through civilian drivers. Until
now it could see exactly one thing: the pointer. `probes/family_body.py` polled
`get_cursor_position` off-thread and nothing else, so a body that is supposed to be a probe of
the desktop was blind to every window on it.

## What changed

`DesktopProbe` is a second off-thread read in the same shape as `CursorProbe`:

* `list_windows` on a `QThreadPool` worker, never the paint thread;
* the reading is bounded to what a body needs — how many windows are on screen, the frontmost
  app and title, and which fields the driver actually returned;
* the body says the frontmost title once when it changes, rather than narrating every poll;
* the reading is carried in `popit.body-input/1` as `sight`, and shown in the right-click menu.

## Measured

`runlogs/toast/bodies/lattice.input.json`, body running, read back after deployment:

```
sight count : 9
front app   : pythonw3.13.exe
front title : pythonw3
fields      : 9
verbs       : ['greet', 'taunt', 'answer', 'name-care', 'withdraw']
controller  : agent:lattice
```

The drone path is separate and reads more: `probes/civilian_driver.py --task all` returns
`ok: true, count: 360` with 8 on-screen windows, the cursor at (1166, 387) and 341 processes,
recorded under `runlogs/toast/drones/` with the pinned button, motion and contour authorities.

## The error I made on the way

The first drone receipt I read showed `ok: true, count: 0`. And I concluded the filter tested a field the driver does not return. I wrote a patch probe on that diagnosis and applied it.

It was wrong. `probes/window_shape.py` measured the real payload: `list_windows` does return
`is_on_screen`, and the filter keeps 8 of 10 rows correctly. The zero came from a read taken
while the driver was not answering — a stale receipt, not broken code.

The change was kept, because two parts of it stand on their own: the reading now distinguishes `ok` from `empty`. And it records `fields` so the driver's schema is observed rather than assumed. The docstring was rewritten to say what actually happened rather than to preserve my first guess.

A second real defect was found and fixed while checking: the combined `--task all` read returned
`ok: null`, because `ok` was read from a dict that has no `ok` key. It now requires every part to
hold and sums their counts.

## What the body still cannot do

It cannot read text off a window, and it does not act on the desktop: no clicking, no typing, no window control.

`family_body.py` is a body, and `civilian_driver.py` is the read-only probe.

Neither is a driver that performs acts, which is deliberate — the family gate authorises reads through the kit and the porter.

And an act is a separate grant with its own receipt.

`read_screen()` remains a stub in the body. The drone gives it the window list and the cursor,
which is sight; reading the pixels of a window is a different capability and is not wired.