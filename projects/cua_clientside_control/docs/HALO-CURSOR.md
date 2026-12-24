# The halo cursor

Read from `deadlock-model-forge/blender/hero_retarget_workbench/nudge_view.py` (21,803 bytes) — the family's
nudge overlay. This is the design the clientside CUA control's cursor follows.

## What the nudge overlay does

Two chains are drawn against each other: the **custom** rig (warm) and the **hero target** (cool). Every bone
gets a **small local halo** whose warmth is its error. Verbatim from the module's own docstring:

> Warm halos belong to the custom rig; cool halos belong to the hero target. Each bone's warm colour is its
> position/rotation error: blue when aligned, green/amber as it moves away, red when it is far. A selected bone
> keeps a warm outline even when it is close. So the bone being nudged is always identifiable.

And the correction that shaped it:

> The old viewport-sized radial field is gone. Each bone gets a small local halo, so a long arm does not wash
> out the hand.

Two more properties, both structural rather than cosmetic:

> Drawing is a POST_PIXEL handler; a failure is recorded in `nudge_overlay_error` and never raised into
> Blender's draw loop. The overlay never changes a mode, a pose, a rest bone or an action.

## The measured values

| constant | value | meaning |
|---|---|---|
| `WARM` | `(1.00, 0.52, 0.14, 1.0)` | the custom/agent side |
| `COOL` | `(0.20, 0.72, 1.00, 0.95)` | the target side |
| `COOL_BRIGHT` | `(0.48, 0.92, 1.00, 1.0)` | the target's focus ring |
| `PANEL` | `(0.045, 0.055, 0.070, 0.88)` | the panel ground |
| `BORDER` | `(0.24, 0.28, 0.34, 1.0)` | panel border |
| `_FIELD_STEPS` | 24 | concentric bands in a halo |
| `_FIELD_SEGMENTS` | 36 | segments per band |

The heat ramp, from `_heat(ratio)`:

    ratio < 0.35   blue  (0.20, 0.62, 1.00) -> green (0.30, 0.88, 0.42)
    ratio < 0.70   green (0.30, 0.88, 0.42) -> amber (1.00, 0.76, 0.18)
    else           amber (1.00, 0.76, 0.18) -> red   (1.00, 0.24, 0.22)

The halo's own falloff, from `_field_color(t)` — **alpha reaches zero at the edge**, which is why a halo
composites without a hard ring:

    core   alpha 0.34
    mid    alpha 0.16
    edge   alpha 0.00

A selected item is drawn larger (`radius = 22.0` against `14.0`) and keeps a warm outline at rest
(`_warm_color` returns `WARM` when selected regardless of error).

## Why this is the right design for a computer-use cursor

Four properties, and each one answers a constraint the owner set for the clientside control:

| the overlay's property | the clientside constraint it satisfies |
|---|---|
| it is a **display-only handler** that "never changes a mode, a pose, a rest bone or an action" | *"a seperate computer cursor instance for cua work that does not change window focusing behavior"* |
| a local halo **per thing**, not one viewport-sized field | the cursor marks the specific target of an act, so a user sees *what* will be touched, not just *that* something happened |
| warmth is **error**, blue→green→amber→red | *"probes must sign the start and end time and if they don't meet those deadlines then the probe needs to reverify"* — **blue is a fresh probe, red is a stale one**, so staleness is visible before the act, not discovered after |
| ledger/`nudge_overlay_error` records failure instead of raising into the draw loop | a permission prompt that throws is a permission prompt that did not appear |

## The mapping onto the clientside control

    WARM  -> the agent's intended act (what CUA is about to do)
    COOL  -> the target under the cursor (what would receive it)
    heat  -> the age of the probe that justifies the act
    local -> one halo at the point of action, never a full-screen dim
    panel -> the permission prompt, drawn on PANEL with BORDER
    edge  -> alpha 0 at the rim, so a prompt never obscures what it is asking about

## What it must never do

The overlay's own rule applies unchanged: **it never changes state.** A cursor that focuses a window changes
state. A cursor that clicks to dismiss a prompt changes state. So the CUA cursor is drawn on a surface that
does not accept focus and does not generate input events — the same discipline as a `POST_PIXEL` handler,
which can draw but cannot pose a bone.

That is the whole point of *"a seperate computer cursor instance"*: the family already proved in Blender that
a capable overlay is possible without commandeering the thing it overlays. The CUA cursor is that overlay on a
desktop instead of a viewport.

## The four refusals the cursor makes visible

From `projects/cua_clientside_control/tickets/CLIENTSIDE-1..4`:

| ticket | refusal | what the halo shows |
|---|---|---|
| permission-prompt-absent | an act with no prompt | no halo is drawn at all, because an unpermitted act is not shown as possible |
| focus-stolen | the cursor taking focus | the halo has no focus ring; a focus ring on the cursor is a defect, not a feature |
| non-streamed-format | a static frame | the halo must animate from a stream; a still image is refused, so the halo never appears over a frozen frame |
| probe-stale | a probe past its deadline | the halo goes amber then red as the signed deadline passes — the reverification demand is visual |

The colour is not decoration. It is the refusal, made legible before the act instead of after it.
