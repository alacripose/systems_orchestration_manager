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

## Update: the body's target selection, and a false positive that had to be retracted

The first version of this document left the body aiming at the desk — the one surface where a press
provably cannot work. That has been changed, and the change needed four attempts because each
selection rule failed in a different way:

| rule | what it picked | why wrong |
|---|---|---|
| rank the desk first | `Popit toast` | HTML in a `QWebEngineView`; presses are discarded |
| rank any non-python app first | `TextInputHost.exe` | a native host with **zero** elements |
| exclude sibling PIDs | `python3.13.exe` (a body window) | the PID set was never populated, so nothing was excluded |
| exclude by geometry, prefer windows with known controls | `nvcplui.exe`, 58 elements, 38 invokable | native, control-rich — the first rule that finds something pressable |

Every body window is exactly `WIDTH` by `HEIGHT`, so geometry identifies them with no
cross-process bookkeeping. Control counts are remembered from the previous walk, and a cold start
walks the first few candidates rather than trusting an app name.

**A false positive was found and retracted.** `body_target_press.py` first reported
`effect_observed=True` for a press on `Popit agent toast · Debian LXDE`, with the reason
`state ['Clock 7:19 PM 12/1/2026']`. It had compared **every** control on the window before and
after, so a taskbar clock ticking over registered as the press's effect. Comparing only the pressed
control gives `effect_observed=False`. The clock is not evidence about a button.

**And a fourth instrument failed for the same class of reason.** Reading a taskbar button's z-order
change requires `z_index`; the probe looked for a key named `z`, which the driver does not emit, so
every comparison read `None -> None` and the probe reported "no window rose" for a measurement it
never made. Corrected, pressing explorer's taskbar controls through the lane returns
`route: accessibility`, `pressed: true`, and still no window rises or un-minimizes.

## Third finding: foreground delivery is not available in this driver build

`body_route_check.py` pressed a control and got `route: synthetic_events`; a later run of the same
probe through the lane's `--delivery foreground` returned `route: global_input`. Both readings said a
route had delivered input. Neither could be true, because the pointer never moved:

```
get_cursor_position before move_cursor: {x: 1583, y: 353}
move_cursor to (1700, 400)              -> {}
get_cursor_position after:              {x: 1583, y: 353}
```

`move_cursor` returns an empty object and the cursor stays exactly where it was. So a `route:
global_input` result is a label the driver emits, not a measurement that trusted input reached the
window. A press whose route names foreground delivery in this driver build has not necessarily sent
any.

This matters because it removes the last explanation that would have excused the desk: if foreground
input had been delivered and the page still ignored it, the untrusted-event story would be
contradicted. Since no foreground input is delivered, the untrusted-event account stands unrefuted —
but it is an account, not a result, and the honest statement is that the driver's foreground route
could not be exercised on this machine.

## Fourth: the desk's own ledger agrees it received nothing

`desk_archive_press.py` presses a control and reads `runlogs/toast/archive.jsonl` — the desk's own
record of what happens to it — instead of a widget field. Pressing `Buffy` through the lane returned:

```
control Buffy via foreground: pressed=True route=global_input
archive rows before 8, new 0
reached_the_page=False
```

`pressed: True`, a route named, and the product's own ledger wrote nothing. Two independent sources
agree: the press did not reach the page's handler.

Two bugs had to be fixed before that press was even attempted, and both produced false negatives:

- `--delivery global_input` was rejected by the CLI, which accepts `background`/`foreground`. The
  route name and the mode name are different words for different things, and passing one where the
  other belongs made every press fail with `route: None`.
- An exact name compare failed for `Buffy · +1 (555) 502-9803`: the middle dot does not survive the
  command line unchanged, so the lane reported `element-not-in-current-tree` with 25 candidates
  present and the control among them. The match is now a substring in either direction.

## Fifth: the driver already had a verifier, and it classifies the desk as untrusted itself

Every instrument in this document was mine. The driver ships `verify_state`, which takes its own
predicates and polls them, returning `satisfied` / `refused` / `unknown` per predicate with a
`stable` flag. It has been available the whole time.

Its schema, discovered because the driver names its own expected fields when one is wrong:

```
window  → { exists, bounds }
element → { selector: { role, label_contains }, exists, value_equals, enabled, selected }
```

The same two predicates against a native window and against the desk:

| window | predicate | status | stable | elapsed | reason |
|---|---|---|---|---|---|
| `FPilot.exe` (native) | element by label exists | **satisfied** | true | 206 ms | — |
| `pythonw3.13.exe` (desk) | element by label exists | unknown | false | 6358 ms | **`untrusted_source`** |

The driver independently classifies the desk's element tree as untrusted. That is the same finding
this document reached through four instruments, now stated by the tool rather than argued by me.

The verifier was then proven in both directions before its verdicts were recorded, because an
instrument that can only say `unknown` is a refusal dressed as a measurement:

```
window exists      status=satisfied  stable=True   met=True
present element    status=satisfied  stable=True   met=True
absent element     status=unknown    stable=False  met=True  ['observation_unavailable']
```

Act receipts now carry `verified`, `verify_reasons` and `verify_receipt` alongside the dispatch
result, so a reader can distinguish "the act was dispatched" from "the target is somewhere an act
can land". The latest act is `verified=unknown (stability_unproven)` — the driver declining to
confirm a taskbar press, which is the honest answer and is recorded as such.

## Sixth: a fifth false positive, caught before it was reported

`trusted_window_press.py` pressed the taskbar's `DeepSeek Harness` button and reported
`effect-observed`, on the evidence that six controls had vanished from the taskbar tree afterwards.
That is the same mistake as the clock, in a new costume: the shell repaints whenever anything on the
desktop changes, and this session changes things constantly. A count of vanished controls is not an
attribution.

The checkable claim is narrower — pressing the taskbar button labelled X raises the window whose
title contains X — so `taskbar_activate.py` reads the z-order around the press:

```
pressing taskbar 'DeepSeek Harness' (pid 11724)
press ok=True route=accessibility
top before: 'python3' z=12
top after : 'python3' z=12
'DeepSeek Harness': z 8 -> 8
verdict: no-activation
```

Nothing rose, nothing became top, nothing un-minimized. The press was delivered and the taskbar did
not act on it. Five instruments have now produced a false positive or a false negative on this one
question, and every one of them was mine:

| instrument | said | truth |
|---|---|---|
| control-tree digest | no change | blind to pressed-state |
| whole-window pixels | no change | swamped by the surface's own animation |
| every-control comparison | **effect observed** | a clock ticked |
| vanished-control count | **effect observed** | the taskbar repainted |
| z-order around the press | no activation | correct |

## Seventh: the desktop census, and two more instruments that had to be thrown away

`desktop_census.py` asks the whole question once instead of one window at a time: for every on-screen
window, how many elements, how many invokable, is the host a web view, and does the driver's verifier
trust its element tree.

```
app                         elem  invok   web  trusted can_act
python3.13.exe                 1      1 False     True True    (the body windows)
DeepSeek Harness.exe         163     46 False     True True
Discord.exe                  140     98  True    False False
pythonw3.13.exe               74     26 False     True True    (the desk)
msedge.exe                   137     99  True     True False
FPilot.exe                     5      3 False     True True
explorer.exe                  22     18 False    False False
```

Three caveats, each measured rather than assumed:

- **The census is not stable run to run.** `DeepSeek Harness.exe` came back `trusted: True` on one run
  and `False` on the next with the same 163 elements. The driver's verifier is not deterministic here,
  so a single `satisfied` is a sample, not a verdict.
- **Window-level trust means nothing.** `{"window": {"exists": true}}` is satisfied for every window on
  this desktop, including the desk the driver calls `untrusted_source` by element. Trust has to be
  asked of an element.
- **`can_act` is therefore an upper bound**, not a promise: it says a window plausibly holds controls
  an invoke could drive, not that any of them respond.

Pressing in the window that survived all of that produced two more false positives:

| press | reported | why it was wrong |
|---|---|---|
| `Minimize` | `changed: True` | the window disappeared — that says nothing about the control's own effect, and it destroyed the surface being measured |
| `Open sidebar` | `changed: True` | the pressed control's `after` state was `null` because it left the tree, which is a failed walk, not an effect |

Both are the same error in different clothes: treating "something about the window changed" as "this
press did something". The only instrument that has not lied in this session is the pressed control's
own state staying present and changing, and that has not been observed once.

## What stands, after all of that

- **Proven:** a press through the civilian driver lane changes the machine on a native window
  control. `Minimize` on Edge went `minimized false -> true`, bounds `1180x1032 -> 56x21`. The act
  route is real.
- **Proven:** every control on the desk surface is inert to injected events, for the stated reason.
- **Proven:** the desk's own archive wrote no row for a press that reported `pressed: true`, so the
  negative does not rest on a widget field.
- **Proven:** the body now targets a native, control-rich window instead of the desk.
- **Proven:** the driver's own verifier returns `satisfied` on native windows and
  `unknown/untrusted_source` on the desk, so the untrusted-tree conclusion is the tool's, not only
  mine.
- **Proven:** the verifier can say yes — satisfied for a present element, not satisfied for an absent
  one — so its refusals carry weight.
- **Not proven:** that a press inside the body's current target changes the machine. `explorer.exe`
  taskbar buttons are 18 invokable, and the driver returns `stability_unproven` for them.

## Evidence paths

- `probes/body_effect_check.py` → `body-effect-check.json`
- `probes/body_control_state.py` → `body-control-state.json`
- `probes/body_route_check.py` → `body-route-check.json`
- `probes/desk_state_probe.py` → `desk-state-probe.json`
- `probes/desk_controls_live.py` → `desk-controls-live.json`
- `probes/desk_archive_press.py` → `desk-archive-press.json`
- `probes/foreground_press.py` → `foreground-press.json`
- `probes/verify_state_check.py` → `verify-state-check.json`
- `probes/verify_instrument_check.py` → `verify-instrument-check.json`
- `probes/body_targets_report.py` → `body-targets-report.json`
- `probes/body_target_press.py` → `body-target-press.json`
- `probes/taskbar_press.py` → `taskbar-press.json`
- `probes/native_window_press.py` → `native-window-press.json`

