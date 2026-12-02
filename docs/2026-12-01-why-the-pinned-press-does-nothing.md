# Why the pinned button presses and nothing happens

The body's pinned button (`contour.json` `controls.plus`, `#dpi-up`) dispatches a real act through
the attested driver. The driver accepts it, reports `route: accessibility` or
`route: synthetic_events`, and returns `ok: true`. Nothing on the desk changes.

This document records what was measured, because four different instruments gave four different
answers before the cause was found, and three of those answers were wrong.

## What was tried, in order

| instrument | answer | why it was wrong |
|---|---|---|
| driver's own receipt | `effect: unverifiable` | honest, but it is the driver declining to answer, not an answer |
| control-tree digest before/after | `no-visible-effect` | a button entering its pressed state adds no element, so the tree correctly does not change |
| whole-window pixel delta | `no-visible-effect` | the surface animates on its own: `idle drift 2255 px` against `act change 1257 px` |
| the pressed control's own `selected`/`value`/`enabled` | `dispatched-no-state-change` | correct measurement; this is the instrument that works |

The fourth instrument was then proven rather than trusted: the desk tree exposes six controls with
real `selected` state (`MIC ON`, `LIVE`, `LATTICE`, `QWEN`, `BUFFY`), all toggles. Pressing `MIC ON`
through the lane returned `ok: true`, `route: accessibility`, and `selected` stayed `false`.

## The two routes, both measured

`probes/body_route_check.py --name "MIC ON"` presses the same toggle two ways:

```
accessibility          pressed=False route=None              changed=False
pixels+postmessage     pressed=True  route=synthetic_events  changed=False
```

The accessibility route on that attempt was refused (stale token — the probe's own read invalidated
it); the pixel route succeeded and reported `synthetic_events`. Neither changed the toggle.

## The cause

The desk window is a `QWebEngineView` (`toast.py:3180`), so its buttons are **HTML, not native
widgets**. The page binds behaviour with JavaScript:

```js
node.addEventListener("click", (event) => { ... });     // ui/toast.js:1078, 1811, and others
```

Chromium does not run a page's trusted-input handlers for events injected through the accessibility
Invoke pattern or through `WM_LBUTTONDOWN/UP` delivered by another process. Those events reach the
renderer and are discarded as untrusted. The control is not inert — the invoke simply never becomes
the click the page is listening for.

This is why every control on the surface behaves identically: `Springboard`, `Settings`, `Pin`,
`LOCAL`, `MIND`, and the roster buttons all accept the act and all change nothing.

## What this means for the objective

The body **does** probe the Windows machine through a civilian driver: it reads windows, walks
control trees, and every read carries a signed `popit.drone-reading/1` receipt whose digest
recomputes. The press is **dispatched and receipted** — that part is real and verified.

What it does **not** do is *act on an HTML control* in a way that changes that control's state,
because no synthetic route can. Claiming otherwise would be the exact failure this whole session
has been about.

## The honest options, none of them done yet

1. **Press native controls only.** The driver works on native Win32/UIA controls. A press target
   chosen from a native application would actually respond. The body's `CONTROL_ROLES` filter should
   prefer a target whose host is not a web view.
2. **Give the desk a native control to press.** The toast could expose one real Win32 button whose
   handler the process already owns, so the body's press lands on something that responds. This
   needs a decision about the desk's own UI, not a driver change.
3. **Drive the page through its own API.** The desk already has authenticated HTTP routes for the
   things those buttons do. A body pressing a web control could call the route instead — but that is
   an HTTP act, not a press, and should not be reported as one.

Option 1 is the smallest honest step: measure whether a press on a **native** control changes state,
using the same instrument that produced `dispatched-no-state-change` here. Until that is measured,
the body's act path is proven only as far as "the driver took the act", which is not the same as
"the machine responded".

## Evidence paths

- `probes/body_effect_check.py` → `body-effect-check.json`
- `probes/body_control_state.py` → `body-control-state.json`
- `probes/body_route_check.py` → `body-route-check.json`
- `probes/desk_state_probe.py` → `desk-state-probe.json`
- `probes/desk_controls_live.py` → `desk-controls-live.json`
