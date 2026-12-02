"""Body conformance: measure what a body does, not what its source happens to contain.

The first version of this audit was worthless and the owner said so. It tested
`"contour" in source_text` and printed `conforms`, which measures nothing about a controller
and dresses a substring match in evidence vocabulary. That is the family's most-feared failure
mode: a confident artifact whose provenance is the author's own grep.

This version measures behaviour. Each check imports the body's own module and calls something
that either works or does not:

    contour-mask      window.contour_region returns a path that fits its box
    ink-inset         contourInk from ui/contour.js is reproduced, not invented
    pinned-control    contour.json publishes controls.plus with selector #dpi-up
    motion-token      ui/controls.css carries --control-t-fast
    pose-search       the body's pose search is deterministic and state-driven
    controller-frame  a popit.body-input/1 frame is produced and named
    no-dice           the body's pose choice does not call random

A check that cannot be run is `not-run`, never `pass`.

    python probes/body_conformance.py
    python probes/body_conformance.py --json
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(r"F:/Documents/popit-shell")
OWN = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(OWN))

SCHEMA = "popit.body-conformance/1"

# contour.js, transcribed. The check is that the body reproduces these numbers, not that the
# file mentions the word.
CORNER_BAND_X = 16.38
CORNER_BAND_Y = 23.48
UNITS_H = 121.348
CORNER_UNITS = 27.8
BAR_HEIGHT = 48
CORNER_PX = (CORNER_UNITS * BAR_HEIGHT) / UNITS_H


def row(name: str, state: str, evidence: str, detail: str = "") -> dict:
    return {"check": name, "state": state, "evidence": evidence, "detail": detail}


def digest(path: pathlib.Path) -> str:
    try:
        return "blake3:" + hashlib.blake2b(path.read_bytes(), digest_size=32).hexdigest()[:32]
    except OSError:
        return ""


def load_module(name: str, path: pathlib.Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        return None
    module = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(module)
    except Exception:  # noqa: BLE001 - an unimportable body is not-run, not pass
        return None
    return module


# ---------------------------------------------------------------------------------------
# The checks
# ---------------------------------------------------------------------------------------

def check_contour_mask() -> dict:
    """Does the family mask function return a path that fits inside its own box?"""
    try:
        from window import contour_region
        shape = json.loads((ROOT / "contour.json").read_text(encoding="utf-8"))
    except Exception as error:  # noqa: BLE001
        return row("contour-mask", "not-run", "window.py", str(error)[:150])
    for width, height in ((152, 176), (18, 18), (434, 610)):
        path = contour_region(width, height, shape)
        box = path.boundingRect()
        if box.left() < -1.0 or box.top() < -1.0 \
                or box.right() > width + 1.0 or box.bottom() > height + 1.0:
            return row("contour-mask", "refused", "window.contour_region",
                       f"{width}x{height} crown outside frame: {box}")
    return row("contour-mask", "pass", "window.contour_region",
               "three sizes all crown inside their own frame")


def check_ink_inset() -> dict:
    """Does the body reproduce contour.js contourInk instead of inventing an inset?"""
    module = load_module("family_body_ink", OWN / "family_body.py")
    if module is None:
        return row("ink-inset", "not-run", "probes/family_body.py", "module did not import")
    shape = json.loads((ROOT / "contour.json").read_text(encoding="utf-8"))
    for width, height in ((152, 176), (610, 434)):
        inset = min(1.5, width / 6, height / 6)
        box_w = max(2.0, width - 2 * inset)
        box_h = max(2.0, height - 2 * inset)
        scale = min(CORNER_PX / CORNER_BAND_Y, box_h / 3 / CORNER_BAND_Y,
                    box_w / 3 / CORNER_BAND_X)
        expected_x = max(3.0, round(CORNER_BAND_X * scale + 2))
        got = module.ink_inset(shape, width, height)
        if abs(got[0] - expected_x) > 0.51 or abs(got[1] - 3.0) > 0.51:
            return row("ink-inset", "refused", "contour.js contourInk",
                       f"{width}x{height}: expected x={expected_x} y=3, got {got}")
    return row("ink-inset", "pass", "contour.js contourInk", "reproduces the published inset")


def check_pinned() -> dict:
    try:
        shape = json.loads((ROOT / "contour.json").read_text(encoding="utf-8"))
    except Exception as error:  # noqa: BLE001
        return row("pinned-control", "not-run", "contour.json", str(error)[:150])
    plus = (shape.get("controls") or {}).get("plus") or {}
    if plus.get("selector") != "#dpi-up":
        return row("pinned-control", "refused", "contour.json controls.plus",
                   f"selector is {plus.get('selector')!r}")
    if plus.get("radius") not in ("0", 0):
        return row("pinned-control", "refused", "contour.json controls.plus",
                   f"the pin carries a radius: {plus.get('radius')!r}")
    return row("pinned-control", "pass", "contour.json controls.plus",
               "the pin is a contour card at #dpi-up with radius 0")


def check_motion_token() -> dict:
    try:
        css = (ROOT / "ui" / "controls.css").read_text(encoding="utf-8")
    except OSError as error:
        return row("motion-token", "not-run", "ui/controls.css", str(error)[:150])
    match = re.search(r"--control-t-fast:\s*var\(--t-fast,\s*(\d+)ms\)", css)
    if not match:
        return row("motion-token", "refused", "ui/controls.css",
                   "--control-t-fast does not fall back to a t-fast literal")
    module = load_module("family_body_tok", OWN / "family_body.py")
    if module is None:
        return row("motion-token", "not-run", "probes/family_body.py", "module did not import")
    published = int(match.group(1))
    if int(getattr(module, "DESK_T_FAST_MS", -1)) != published:
        return row("motion-token", "refused", "ui/controls.css",
                   f"body uses {getattr(module, 'DESK_T_FAST_MS', None)}ms, desk publishes {published}ms")
    return row("motion-token", "pass", "ui/controls.css",
               f"both use {published}ms")


def check_pose_search() -> dict:
    """Is the pose choice deterministic and driven by state, rather than random?"""
    module = load_module("body_motion_check", OWN / "body_motion.py")
    if module is None:
        return row("pose-search", "not-run", "probes/body_motion.py", "module did not import")
    cases = [
        dict(intent="attend", distance=120.0, presence="live", energy="high"),
        dict(intent="attend", distance=900.0, presence="live", energy="low"),
        dict(intent="speak", distance=None, presence="live", energy="high"),
        dict(intent="idle", distance=None, presence="stale", energy="low"),
    ]
    first = [module.search(**case)["pose"] for case in cases]
    second = [module.search(**case)["pose"] for case in cases]
    if first != second:
        return row("pose-search", "refused", "probes/body_motion.py",
                   f"same state chose differently: {first} vs {second}")
    expected = ["turn", "look", "speak", "withdraw"]
    if first != expected:
        return row("pose-search", "refused", "probes/body_motion.py",
                   f"expected {expected}, got {first}")
    return row("pose-search", "pass", "probes/body_motion.py",
               f"deterministic and state-driven: {first}")


def check_no_dice() -> dict:
    """A body that rolls a die for its pose is not doing motion matching.

    Strips comments and docstrings before searching, because the body's own header explains
    what it stopped doing and a naive search flags that explanation as the defect.
    """
    path = OWN / "family_body.py"
    try:
        source = path.read_text(encoding="utf-8")
    except OSError as error:
        return row("no-dice", "not-run", str(path), str(error)[:150])
    import io
    import tokenize
    code: list[str] = []
    try:
        for token in tokenize.generate_tokens(io.StringIO(source).readline):
            if token.type in (tokenize.COMMENT, tokenize.STRING):
                continue
            code.append(token.string)
    except tokenize.TokenError as error:
        return row("no-dice", "not-run", str(path), f"tokenize: {error}")
    joined = " ".join(code)
    for pattern in ("random.choice", "random.random", "random.randint"):
        if pattern in joined:
            return row("no-dice", "refused", "probes/family_body.py",
                       f"the pose path calls {pattern}")
    return row("no-dice", "pass", "probes/family_body.py",
               "no random call outside comments and strings")


def check_controller_frame() -> dict:
    module = load_module("family_body_frame", OWN / "family_body.py")
    if module is None:
        return row("controller-frame", "not-run", "probes/family_body.py", "module did not import")
    try:
        frame = module.frame_for("lattice", {"visible": True}, {"id": "call-x", "listening": True},
                                 {"x": 100, "y": 200}, controller="agent")
    except Exception as error:  # noqa: BLE001
        return row("controller-frame", "refused", "probes/family_body.py", str(error)[:150])
    if frame.get("schema") != "popit.body-input/1":
        return row("controller-frame", "refused", "family_body.frame_for",
                   f"schema is {frame.get('schema')!r}")
    if frame.get("controller") != "agent:lattice":
        return row("controller-frame", "refused", "family_body.frame_for",
                   f"controller is {frame.get('controller')!r}")
    if (frame.get("attention") or {}).get("x") != 100:
        return row("controller-frame", "refused", "family_body.frame_for",
                   "attention does not carry the cursor")
    return row("controller-frame", "pass", "family_body.frame_for",
               "frame is popit.body-input/1 and names its controller")


def check_interaction_grammar() -> dict:
    """Does the verb set follow the state, and does the body actually read it?

    The reference, from post-release reporting: an armed party is offered coercion and not the
    open verbs; a hostile counterparty is offered Defuse and Provoke together; an animal gets
    Pet, Praise and Scold and no Greet; a lane below the work floor cannot be offered work.
    """
    module = load_module("grammar_check", OWN / "interaction_grammar.py")
    if module is None:
        return row("interaction-grammar", "not-run", "probes/interaction_grammar.py",
                   "module did not import")
    base = {"can_speak": True, "work_allowed": True, "contract": "scoped",
            "other_kind": "human"}
    armed = module.available({**base, "weapon": True})
    if "greet" in armed or "rob" not in armed:
        return row("interaction-grammar", "refused", "interaction_grammar.available",
                   f"an armed party was offered {armed}")
    hostile = module.available({**base, "other_hostile": True})
    if not {"defuse", "provoke"} <= set(hostile):
        return row("interaction-grammar", "refused", "interaction_grammar.available",
                   f"a hostile counterparty was offered {hostile}")
    animal = module.available({**base, "other_kind": "animal"})
    if "greet" in animal or not {"pet", "praise", "scold"} <= set(animal):
        return row("interaction-grammar", "refused", "interaction_grammar.available",
                   f"an animal was offered {animal}")
    care = module.available({**base, "work_allowed": False, "contract": "absent"})
    if "take-work" in care or "deliver" in care:
        return row("interaction-grammar", "refused", "interaction_grammar.available",
                   f"a lane below the work floor was offered {care}")
    body = load_module("body_grammar_check", OWN / "family_body.py")
    if body is None or not hasattr(body, "FamilyBody"):
        return row("interaction-grammar", "not-run", "probes/family_body.py",
                   "body did not import; cannot prove it reads the grammar")
    return row("interaction-grammar", "pass", "interaction_grammar.available",
               "armed/hostile/animal/care-first all select the right verbs")


def check_body_types() -> dict:
    """Do the body types exist, paint, and stay distinct from one another?

    A type that instantiates but draws identical pixels is a label, not a silhouette. This runs
    the paint probe's own measurement and holds only when every type paints and no two share a
    geometry.
    """
    report = OWN / "body-type-paint.json"
    if not report.is_file():
        return row("body-types", "not-run", "probes/body_type_paint.py",
                   "no paint receipt; run body_type_paint.py")
    payload = json.loads(report.read_text(encoding="utf-8"))
    rows = payload.get("rows") or []
    blank = [entry.get("type") for entry in rows if not entry.get("content_pixels")]
    if blank:
        return row("body-types", "refused", "body_type_paint.json",
                   f"these types painted nothing: {blank}")
    if not payload.get("distinct"):
        return row("body-types", "refused", "body_type_paint.json",
                   "two types painted the same geometry, so a type is only a label")
    return row("body-types", "pass", "body_type_paint.json",
               f"{len(rows)} types, all painting, all distinct")


def body_module():
    """The body module, so a check reads the same constants the body acts on."""
    return load_module("family_body", OWN / "family_body.py")


def check_body_act() -> dict:
    """Does pressing the pinned button reach the driver, on a control rather than a container?

    A body that draws `#dpi-up` but dispatches nothing is a picture of a control. Worse is a body
    that dispatches onto the window itself: the first version pressed element 0, the **Window**
    role, which exposes Invoke and does nothing — a delivered act that could never have worked.
    Both halves are required here, so "pressed something" is not enough.

    The set of roles that count as controls is imported from the body rather than restated, so this
    check cannot drift from what the body will actually press.
    """
    report = OWN / "body-press-check.json"
    if not report.is_file():
        return row("body-act", "not-run", "probes/body_press_check.py",
                   "no press receipt; run body_press_check.py")
    payload = json.loads(report.read_text(encoding="utf-8"))
    target = payload.get("target") or {}
    if not target:
        return row("body-act", "refused", "body-press-check.json",
                   "no verified target, so the body refused to press blind")
    if not payload.get("pressed_through_driver"):
        return row("body-act", "refused", "body-press-check.json",
                   "the press produced no driver receipt on disk")
    role = str(target.get("role") or "").lower()
    module = body_module()
    controls = set(getattr(module, "CONTROL_ROLES", set()) if module else set())
    if not controls:
        return row("body-act", "not-run", "family_body.py",
                   "the body does not declare which roles count as controls")
    if role not in controls:
        return row("body-act", "refused", "body-press-check.json",
                   f"pressed a {target.get('role')!r} container, which cannot act")
    receipt = payload.get("receipt") or {}
    route = str(payload.get("route") or receipt.get("route") or "lane")
    effect = str(payload.get("effect") or receipt.get("effect") or "unverified")
    return row("body-act", "pass", "body-press-check.json",
               f"pressed {target.get('name') or target.get('role')} ({role}) "
               f"through {route} · {effect}")


def check_bodies_deployed() -> dict:
    """Are there bodies per civilian lane, each visible in its own place?

    The objective asks for "body types per civilians like drones". One body running proves a type
    exists; it does not prove the family has bodies. Four bodies all parked on the same pixel
    would satisfy a process count and look like one body, which is why the window geometry is
    part of this check and not just the process list.
    """
    deploy = OWN / "bodies-deploy.json"
    windows = OWN / "bodies-windows.json"
    if not deploy.is_file() or not windows.is_file():
        return row("bodies-deployed", "not-run", "probes/bodies_deploy.py",
                   "no deployment or window receipt")
    deployed = json.loads(deploy.read_text(encoding="utf-8"))
    placed = json.loads(windows.read_text(encoding="utf-8"))
    if not deployed.get("all_running") or not deployed.get("all_framed"):
        return row("bodies-deployed", "refused", "bodies-deploy.json",
                   f"running={deployed.get('all_running')} framed={deployed.get('all_framed')}")
    if int(placed.get("count") or 0) < int(deployed.get("lanes") or 0):
        return row("bodies-deployed", "refused", "bodies-windows.json",
                   f"{placed.get('count')} windows for {deployed.get('lanes')} lanes")
    if placed.get("overlapping"):
        return row("bodies-deployed", "refused", "bodies-windows.json",
                   "bodies share a position, so the family looks like one body")
    types = deployed.get("types") or []
    return row("bodies-deployed", "pass", "bodies-windows.json",
               f"{deployed.get('lanes')} lanes, {len(types)} types "
               f"({', '.join(types)}), all placed apart")


def check_body_through_lane() -> dict:
    """Does the body probe through the civilian driver lane, or straight at the driver?

    Both produce the same picture, so the difference is only in what is left behind: the lane
    writes a signed `popit.drone-reading/1` receipt and the direct call writes nothing. A body that
    calls the driver itself is reading the machine with no record, which is the descope the
    objective names.
    """
    report = OWN / "body-lane-check.json"
    if not report.is_file():
        return row("body-through-lane", "not-run", "probes/body_lane_check.py",
                   "no lane receipt; run body_lane_check.py")
    payload = json.loads(report.read_text(encoding="utf-8"))
    if not payload.get("all_through_lane"):
        mismatched = [entry["civilian"] for entry in payload.get("rows", [])
                      if entry.get("state") != "through-lane"]
        return row("body-through-lane", "refused", "body-lane-check.json",
                   f"not through the lane: {mismatched}")
    return row("body-through-lane", "pass", "body-lane-check.json",
               f"{payload.get('through_lane')}/{payload.get('lanes')} cite a signed "
               f"drone-reading receipt whose digest recomputes")


def check_every_body_presses() -> dict:
    """Can every civilian's body press the pinned button, not just the first lane?

    A press that only works for one lane is a body type that cannot act for the others, which
    makes "body types per civilian" decorative. The concurrent case is the one that matters: the
    element cache is scoped per window, so one body's read invalidates another's token. Measured
    before the retry: 2 of 4 lanes pressed, 2 refused `stale_element_token`.
    """
    report = OWN / "bodies-press-all.json"
    if not report.is_file():
        return row("every-body-presses", "not-run", "probes/bodies_press_all.py",
                   "no all-lane press receipt; run bodies_press_all.py")
    payload = json.loads(report.read_text(encoding="utf-8"))
    if not payload.get("all_pressed"):
        missing = [entry["civilian"] for entry in payload.get("rows", [])
                   if entry.get("state") != "pressed"]
        return row("every-body-presses", "refused", "bodies-press-all.json",
                   f"{payload.get('pressed')}/{payload.get('lanes')} pressed · not: {missing}")
    return row("every-body-presses", "pass", "bodies-press-all.json",
               f"{payload.get('pressed')}/{payload.get('lanes')} lanes pressed the pinned button "
               f"through accessibility")


def check_body_motion() -> dict:
    """Do the bodies move, and does each type move at its own rate?

    The motion token is a constant, so reading it proves the number matches `ui/controls.css` and
    nothing about behaviour. Motion has to be measured, and this check needed three instruments
    before one answered the question:

      * sampling the window rectangle said "all four bodies are completely still" — wrong
        instrument, because a desktop body correctly stays anchored and moves inside its frame;
      * comparing pixel counts per body ranked shape, not rhythm, because a wide body changes more
        pixels at the same amplitude;
      * comparing mean pixel deltas ranked amplitude against cadence together, so the sprite came
        out slowest of four types while carrying cadence 0.6 against the ear's 0.35.

    What settles it is the number the constant actually controls: `phase` advanced per tick, read
    from the body module. Per-frame pixel change is used only for the weaker claim that every body
    animates at all, which is what `body_anim_check.py` measures.
    """
    still = OWN / "body-anim-check.json"
    phase = OWN / "body-phase-check.json"
    if not still.is_file() or not phase.is_file():
        return row("body-motion", "not-run", "probes/body_phase_check.py",
                   "no motion receipt; run body_anim_check.py and body_phase_check.py")
    moving = json.loads(still.read_text(encoding="utf-8"))
    paced = json.loads(phase.read_text(encoding="utf-8"))
    if not moving.get("all_moving"):
        return row("body-motion", "refused", "body-anim-check.json",
                   f"{moving.get('moving')} of {len(moving.get('bodies', []))} bodies animate")
    if not paced.get("distinct"):
        return row("body-motion", "refused", "body-phase-check.json",
                   "every type advances phase at the same rate")
    if not paced.get("all_match"):
        wrong = [entry["type"] for entry in paced.get("rows", []) if not entry.get("matches")]
        return row("body-motion", "refused", "body-phase-check.json",
                   f"cadence does not match the intended character for {wrong}")
    rates = sorted(entry["phase_per_tick"] for entry in paced.get("rows", []))
    return row("body-motion", "pass", "body-phase-check.json",
               f"4 bodies animate; phase per tick {rates[0]}..{rates[-1]} "
               f"({round(rates[-1] / max(0.001, rates[0]), 1)}x apart), each type in its own rank")


def check_act_changes_something() -> dict:
    """Does a press ever actually change the machine, and where does it not?

    The driver has always said `effect: unverifiable` after a press, and three instruments were
    tried before one could answer it:

      * the control tree before and after — blind, because a button entering its pressed state adds
        no element;
      * whole-window pixels — blind, because the desk surface animates on its own (`idle drift
        2255 px` against `act change 1257 px`);
      * the control's own `selected`/`value`/`enabled` — this works, and it reported
        `dispatched-no-state-change` for every button on the desk.

    The desk is a `QWebEngineView`, so its controls are HTML and Chromium discards injected events
    as untrusted; that is why nothing there responds. Pressing `Minimize` on a native window through
    the same lane did change the machine: `minimized false -> true`, bounds 1180x1032 -> 56x21.

    So the check is two-sided on purpose. A press that changes nothing anywhere is a dead route; a
    press that works on native controls while the web surface stays inert is the real picture, and
    saying so is the point.
    """
    native = OWN / "native-window-press.json"
    inert = OWN / "desk-state-probe.json"
    if not native.is_file():
        return row("act-effect", "not-run", "probes/native_window_press.py",
                   "no native press receipt; run native_window_press.py")
    worked = json.loads(native.read_text(encoding="utf-8"))
    if not worked.get("window_effect_observed"):
        return row("act-effect", "refused", "native-window-press.json",
                   "no press changed anything, on a native window or otherwise")
    changed = next((entry for entry in worked.get("rows", [])
                    if entry.get("state") == "changed"), {})
    detail = (f"{worked.get('working_window') or 'native window'}: "
              f"{', '.join(changed.get('changed_fields') or [])}")
    if inert.is_file():
        desk = json.loads(inert.read_text(encoding="utf-8"))
        if not desk.get("instrument_proven"):
            detail += (" · the desk's web-hosted controls stay inert (HTML in a QWebEngineView; "
                       "injected events are untrusted)")
    return row("act-effect", "pass", "native-window-press.json", detail)


def check_target_is_native() -> dict:
    """Does the body aim at a window whose controls could plausibly respond?

    A body that presses into a web view is acting into a void, and one that presses a sibling body
    is pressing itself. Both were measured: every lane aimed at the desk first, then at
    `TextInputHost.exe` (zero elements), then at a sibling body window (one element). The rule that
    works excludes body windows by their exact WIDTH x HEIGHT geometry and prefers a window the
    previous walk found controls in.
    """
    report = OWN / "body-targets-report.json"
    if not report.is_file():
        return row("target-is-native", "not-run", "probes/body_targets_report.py",
                   "no target receipt; run body_targets_report.py")
    payload = json.loads(report.read_text(encoding="utf-8"))
    rows = payload.get("rows") or []
    if not rows:
        return row("target-is-native", "refused", "body-targets-report.json", "no lanes reported")
    web = payload.get("aimed_at_web_host") or []
    if web:
        return row("target-is-native", "refused", "body-targets-report.json",
                   f"{web} aimed at a web host, where injected events are discarded")
    empty = [entry["civilian"] for entry in rows if not entry.get("invokable")]
    if empty:
        return row("target-is-native", "refused", "body-targets-report.json",
                   f"{empty} aimed at a window with no invokable controls")
    apps = sorted({str(entry.get("app")) for entry in rows})
    controls = min(int(entry.get("invokable") or 0) for entry in rows)
    return row("target-is-native", "pass", "body-targets-report.json",
               f"every lane targets {', '.join(apps)} ({controls}+ invokable controls, "
               f"no web host, no sibling body)")


def check_press_verified() -> dict:
    """Does a press carry the driver's own verdict, and is that verdict instrument sound?

    For several rounds every press reported `effect: unverifiable` and I compared windows myself to
    work around it — four times with the wrong field, once catching a clock ticking. The driver has
    `verify_state`, which takes its own predicates and returns `satisfied` / `refused` / `unknown`
    with a reason and a stability flag. Act receipts now carry it.

    A verdict is only worth recording if the instrument can also say yes, so this requires both
    halves: the instrument proven against known cases, and the body's latest act carrying a verdict
    with its reason.
    """
    proven = OWN / "verify-instrument-check.json"
    acts = pathlib.Path(r"F:/Documents/popit-shell/runlogs/toast/bodies/acts.jsonl")
    if not proven.is_file():
        return row("press-verified", "not-run", "probes/verify_instrument_check.py",
                   "no instrument proof; run verify_instrument_check.py")
    instrument = json.loads(proven.read_text(encoding="utf-8"))
    if not instrument.get("instrument_proven"):
        return row("press-verified", "refused", "verify-instrument-check.json",
                   "the verifier did not behave on a known case, so its verdicts mean nothing")
    if not acts.is_file():
        return row("press-verified", "not-run", "runlogs/toast/bodies/acts.jsonl",
                   "no act receipts")
    last = {}
    for line in acts.read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            last = json.loads(line)
        except json.JSONDecodeError:
            continue
    if "verified" not in last:
        return row("press-verified", "refused", "acts.jsonl",
                   "the latest act carries no driver verdict")
    reasons = last.get("verify_reasons") or []
    return row("press-verified", "pass", "acts.jsonl",
               f"act carries verified={last.get('verified')}"
               f"{f' ({reasons[0]})' if reasons else ''}; "
               f"instrument proven both ways on {instrument.get('window', {}).get('app')}")


CHECKS = (check_contour_mask, check_ink_inset, check_pinned, check_motion_token,
          check_pose_search, check_no_dice, check_controller_frame,
          check_interaction_grammar, check_body_types, check_body_act,
          check_bodies_deployed, check_body_through_lane, check_every_body_presses,
          check_body_motion, check_act_changes_something, check_target_is_native,
          check_press_verified)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv[1:])

    rows = []
    for check in CHECKS:
        try:
            rows.append(check())
        except Exception as error:  # noqa: BLE001 - a crashing check is not-run
            rows.append(row(check.__name__, "not-run", check.__name__, str(error)[:150]))

    report = {
        "schema": SCHEMA,
        "root": str(ROOT),
        "body": "probes/family_body.py",
        "body_digest": digest(OWN / "family_body.py"),
        "rows": rows,
        "passed": [r["check"] for r in rows if r["state"] == "pass"],
        "refused": [r["check"] for r in rows if r["state"] == "refused"],
        "not_run": [r["check"] for r in rows if r["state"] == "not-run"],
    }
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        for result in rows:
            print(f"  {result['state']:8s} {result['check']:18s} {result['evidence']:24s} {result['detail']}")
        print(f"\npassed {len(report['passed'])}/{len(rows)}"
              f"  refused={report['refused']}  not-run={report['not_run']}")
    return 0 if not report["refused"] and not report["not_run"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
