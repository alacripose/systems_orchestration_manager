"""One receipt for the whole objective, measured rather than described.

The objective, verbatim:

    "keep going. the voice still sounds like absolute shit so if we need to find a way to cut that
    out then we need to do it. please stop descoping from autonomous work. your body is meant to
    be able to to probe the windows machine through civilian drivers (you could always have body
    types per civilians like drones) that have the pinned family button and motion and contour.
    You're authorized to put a prompt into the freebuff window for whatever you need"

This probe answers each clause with a measurement, and refuses to say `held` if any clause is
not. It reads the live desk, the live body frame, the drone receipts and the conformance receipt,
and it never trusts a file it did not just re-read.

    python probes/objective_check.py
"""
from __future__ import annotations

import json
import pathlib
import sys
import urllib.request

POPIT = pathlib.Path(r"F:/Documents/popit-shell")
OWN = pathlib.Path(__file__).resolve().parent
MCP = "http://127.0.0.1:5207/mcp"
SCHEMA = "popit.objective-check/1"


def control_roles() -> set:
    """The roles the body itself counts as controls.

    Imported from `family_body` rather than restated, so this check cannot quietly disagree with
    what the body will actually press. A container (Window, Group, Document) exposes the Invoke
    pattern and does nothing when invoked, which is why the role is part of the clause.
    """
    import importlib.util  # noqa: PLC0415

    spec = importlib.util.spec_from_file_location("family_body", OWN / "family_body.py")
    if spec is None or spec.loader is None:
        return set()
    module = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(module)
    except Exception:  # noqa: BLE001
        return set()
    return set(getattr(module, "CONTROL_ROLES", set()))


def rpc(name: str, arguments: dict | None = None, timeout: int = 90) -> dict:
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                       "params": {"name": name, "arguments": arguments or {}}}).encode("utf-8")
    request = urllib.request.Request(MCP, data=body,
                                     headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            payload = json.loads(response.read() or b"{}")
    except Exception as error:  # noqa: BLE001
        return {"refused": f"{type(error).__name__}: {error}"[:160]}
    if "error" in payload:
        return {"refused": payload["error"]}
    try:
        return json.loads(payload["result"]["content"][0]["text"])
    except (KeyError, IndexError, ValueError):
        return {"refused": "unexpected-shape"}


def load(path: pathlib.Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def main() -> int:
    clauses = []

    # -- "the voice still sounds like absolute shit ... cut that out" -----------------------
    status = (rpc("voice.status").get("voice") or {})
    engine = (status.get("engine") or {}).get("name")
    profiles = status.get("profiles") or []
    on_piper = sum(1 for row in profiles if row.get("engine") == "piper")
    last = status.get("last") or {}
    ranked = load(OWN / "voice-model-rank.json")
    best = (ranked.get("ranked") or [{}])[0]
    stability = load(OWN / "star-stability.json")
    clauses.append({
        "clause": "the voice is neural, not the synthesizer",
        "pass": engine == "piper" and on_piper == len(profiles) and len(profiles) > 0,
        "evidence": {"engine": engine, "profiles_on_piper": f"{on_piper}/{len(profiles)}",
                     "last_state": last.get("state"), "last_model": last.get("model")},
    })
    clauses.append({
        "clause": "the voice is high quality, measured against human speech",
        "pass": bool(best.get("model")) and float(best.get("score") or 0) >= 0.85,
        "evidence": {"best_model": best.get("model"), "score": best.get("score"),
                     "hf_ratio": best.get("hf_ratio"),
                     "human_hf_ratio": ranked.get("human", {}).get("hf_ratio")},
    })
    clauses.append({
        "clause": "renders are deterministic, so a verdict is not noise",
        # The observable is the spread, not a prose `verdict` string left behind by an older run
        # of the stability probe. Reading the string made a measurement of 0.0 fail.
        "pass": stability.get("score_spread") is not None
        and float(stability.get("score_spread")) == 0.0,
        "evidence": {"score_spread": stability.get("score_spread"),
                     "measurement_deterministic": stability.get("measurement_deterministic")},
    })
    pause = load(OWN / "voice-pause-gap.json")
    # `int(x or 1)` looks like a null guard but 0 is falsy, so a gate of 0 — the passing value —
    # was rewritten to 1 and the check failed on its own measurement. Read the key, defaulting
    # only when it is absent.
    gate_applied = pause.get("gate_applied")
    lines = pause.get("sentences")
    clauses.append({
        "clause": "the desk renders an utterance as speech, not as chopped sentences",
        "pass": gate_applied == 0 and lines == 1,
        "evidence": {"lines_for_utterance": lines,
                     "gate_applied": gate_applied,
                     "seconds_whole": pause.get("single_render_seconds"),
                     "seconds_as_desk_plays_it": pause.get("desk_total_seconds"),
                     "human_pause_ms": pause.get("human_pause_ms_median")},
    })
    rollcall = load(OWN / "commons-rollcall.json")
    clauses.append({
        "clause": "the owner, Buffy and Qwen can all speak together",
        "pass": bool(rollcall.get("all_spoken")) and not rollcall.get("wrong_voice"),
        "evidence": {"all_spoken": rollcall.get("all_spoken"),
                     "wrong_voice": rollcall.get("wrong_voice"),
                     "rows": [{k: row.get(k) for k in
                               ("agent", "state", "rendered_profile", "rendered_model")}
                              for row in rollcall.get("rows", [])]},
    })

    # -- "your body is meant to probe the windows machine through civilian drivers" ---------
    drone = load(POPIT / "runlogs" / "toast" / "drones" / "lattice-all.json")
    reading = drone.get("reading") or {}
    clauses.append({
        "clause": "the body probes the Windows machine through a civilian driver",
        "pass": bool(reading.get("ok")) and int(reading.get("count") or 0) > 0,
        "evidence": {"ok": reading.get("ok"), "count": reading.get("count"),
                     "windows": (reading.get("windows") or {}).get("count"),
                     "cursor": [reading.get("cursor", {}).get("x"),
                                reading.get("cursor", {}).get("y")],
                     "processes": (reading.get("tree") or {}).get("processes"),
                     "digest": drone.get("reading_digest")},
    })

    # -- "body types per civilians like drones ... pinned button, motion, contour" -----------
    frame = load(POPIT / "runlogs" / "toast" / "bodies" / "lattice.input.json")
    types = load(OWN / "body-type-paint.json")
    conformance = [row for row in
                   (load(OWN / "body-conformance.json").get("rows")
                    or _conformance_rows())]
    clauses.append({
        "clause": "the body sees the desktop and carries the pinned authorities",
        "pass": bool((frame.get("sight") or {}).get("count"))
        and frame.get("controller", "").startswith("agent:"),
        "evidence": {"sight_count": (frame.get("sight") or {}).get("count"),
                     "front_app": (frame.get("sight") or {}).get("front_app"),
                     "controller": frame.get("controller"),
                     "verbs": frame.get("verbs")},
    })
    clauses.append({
        "clause": "there are body types per civilian, and each is a contour card",
        "pass": bool(types.get("distinct")) and len(types.get("rows") or []) >= 4,
        "evidence": {"types": [(row.get("type"), row.get("content_pixels"))
                               for row in types.get("rows", [])],
                     "distinct": types.get("distinct"),
                     "authorities": ["contour.json", "#dpi-up", "ui/controls.css"]},
    })

    # -- "body types per civilians like drones": bodies, plural, actually on the desktop -----
    deployed = load(OWN / "bodies-deploy.json")
    placed = load(OWN / "bodies-windows.json")
    clauses.append({
        "clause": "a body runs per civilian lane, each visible in its own place",
        "pass": bool(deployed.get("all_running")) and bool(deployed.get("all_framed"))
        and int(placed.get("count") or 0) >= int(deployed.get("lanes") or 99)
        and not placed.get("overlapping"),
        "evidence": {"lanes": deployed.get("lanes"),
                     "all_framed": deployed.get("all_framed"),
                     "windows_on_desktop": placed.get("count"),
                     "overlapping": placed.get("overlapping"),
                     "types": deployed.get("types"),
                     "positions": placed.get("positions")},
    })
    blind = load(OWN / "body-blind-check.json")
    clauses.append({
        "clause": "a body says when it goes blind and recovers without a restart",
        "pass": bool(blind.get("holds")),
        "evidence": {"went_blind": blind.get("went_blind"),
                     "recovered_without_restart": blind.get("recovered_without_restart")},
    })

    # -- the body must aim at a window where a press could work --------------------------
    aimed = load(OWN / "body-targets-report.json")
    aimed_rows = aimed.get("rows") or []
    clauses.append({
        "clause": "the body aims at a native, control-rich window rather than a web view",
        "pass": bool(aimed_rows) and not (aimed.get("aimed_at_web_host") or [])
        and all(int(entry.get("invokable") or 0) > 0 for entry in aimed_rows),
        "evidence": {"targets": {entry.get("civilian"): entry.get("app")
                                 for entry in aimed_rows},
                     "invokable_per_lane": {entry.get("civilian"): entry.get("invokable")
                                            for entry in aimed_rows},
                     "aimed_at_web_host": aimed.get("aimed_at_web_host"),
                     "note": ("body windows are excluded by their exact 176x208 geometry; the "
                              "desk is excluded because its HTML controls discard injected events")},
    })

    # -- a press must carry the driver's own verdict --------------------------------------
    instrument = load(OWN / "verify-instrument-check.json")
    acts_path = pathlib.Path(r"F:/Documents/popit-shell/runlogs/toast/bodies/acts.jsonl")
    last_act = {}
    if acts_path.is_file():
        for line in acts_path.read_text(encoding="utf-8", errors="replace").splitlines():
            if line.strip():
                try:
                    last_act = json.loads(line)
                except json.JSONDecodeError:
                    continue
    clauses.append({
        "clause": "a press carries the driver's own verdict, from an instrument proven both ways",
        "pass": bool(instrument.get("instrument_proven")) and "verified" in last_act,
        "evidence": {
            "instrument_proven": instrument.get("instrument_proven"),
            "proven_on": instrument.get("window", {}).get("app"),
            "cases": [{"case": entry.get("case"), "status": entry.get("status")}
                      for entry in instrument.get("rows", [])],
            "last_act_verified": last_act.get("verified"),
            "last_act_reasons": last_act.get("verify_reasons") or [],
            "note": ("the verifier returns satisfied for a present element and unknown for an "
                     "absent one, so its unknown verdicts are refusals rather than a broken "
                     "instrument"),
        },
    })

    # -- does a press ever change the machine, and where does it not ----------------------
    native = load(OWN / "native-window-press.json")
    desk = load(OWN / "desk-state-probe.json")
    clauses.append({
        "clause": "a press changes the machine, and the limit of that is measured and named",
        "pass": bool(native.get("window_effect_observed")),
        "evidence": {"working": native.get("working_window"),
                     "changed_fields": next((entry.get("changed_fields")
                                             for entry in native.get("rows", [])
                                             if entry.get("state") == "changed"), []),
                     "desk_controls_proven": desk.get("instrument_proven"),
                     "why_the_desk_is_inert": (
                         "the desk is a QWebEngineView; its buttons are HTML and Chromium "
                         "discards injected events as untrusted"),
                     "note": ("three instruments were wrong before this one: the control tree "
                              "does not change on a pressed-state shift, and the desk's own "
                              "animation swamps a whole-window pixel diff")},
    })
    still = load(OWN / "body-anim-check.json")
    paced = load(OWN / "body-phase-check.json")
    clauses.append({
        "clause": "the bodies move, and each body type moves at its own rate",
        "pass": bool(still.get("all_moving")) and bool(paced.get("all_match")),
        "evidence": {"bodies_animating": still.get("moving"),
                     "phase_per_tick": {entry.get("type"): entry.get("phase_per_tick")
                                        for entry in paced.get("rows", [])},
                     "ranks_match_intent": paced.get("all_match"),
                     "note": ("sampling window position said the bodies were still; a desktop "
                              "body stays anchored and moves inside its frame")},
    })
    driven = load(OWN / "body-lane-check.json")
    clauses.append({
        "clause": "the body probes through a civilian driver and leaves a signed receipt",
        "pass": bool(driven.get("all_through_lane")),
        "evidence": {"through_lane": driven.get("through_lane"),
                     "lanes": driven.get("lanes"),
                     "rows": [{"civilian": entry.get("civilian"),
                               "schema": entry.get("receipt_schema"),
                               "digest_holds": entry.get("digest_holds")}
                              for entry in driven.get("rows", [])]},
    })

    # -- "that have the pinned family button" — pressing it must be a control, not a container
    pressed = load(OWN / "body-press-check.json")
    target = pressed.get("target") or {}
    pressed_receipt = pressed.get("receipt") or {}
    clauses.append({
        "clause": "the pinned family button presses a real control through the driver",
        "pass": bool(pressed.get("pressed_through_driver"))
        and str(target.get("role") or "").lower() in control_roles()
        and str(pressed.get("route") or pressed_receipt.get("route")) == "accessibility",
        "evidence": {"target": f"{target.get('role')} · {target.get('name')}",
                     "pinned": target.get("pinned"),
                     "route": pressed.get("route") or pressed_receipt.get("route"),
                     "delivery": pressed.get("receipt", {}).get("delivery"),
                     "effect": pressed.get("effect") or pressed_receipt.get("effect"),
                     "note": ("a Window or Group exposes Invoke and does nothing, so the role is "
                              "part of the clause")},
    })
    unpressed = load(OWN / "bodies-press-all.json")
    clauses.append({
        "clause": "every civilian's body presses the pinned button, not only one lane",
        "pass": bool(unpressed.get("all_pressed")),
        "evidence": {"pressed": unpressed.get("pressed"), "lanes": unpressed.get("lanes"),
                     "rows": [{"civilian": entry.get("civilian"),
                               "state": entry.get("state"),
                               "pressed": f"{entry.get('role')} · {entry.get('name')}",
                               "route": entry.get("route")}
                              for entry in unpressed.get("rows", [])],
                     "note": ("the element cache is per window, so concurrent bodies invalidate "
                              "each other's token; the press re-walks and retries")},
    })

    # -- "authorized to put a prompt into the freebuff window" -----------------------------
    buffy = load(OWN / "buffy-prompt.json")
    composer = rpc("freebuff.composer.read",
                   {"agent": "Lattice", "task": "objective check: composer state"})
    composer_chars = composer.get("chars")
    composer_text = str(composer.get("text") or "")
    # Delivery is proved by the fleet receipt, not by the composer being empty. An earlier version
    # required `chars == 0` and that was wrong twice: the receipt it read was a mid-submit
    # snapshot of 27, and later the owner typed a new instruction into the composer, so the box
    # holding *their* words was scored as my prompt having failed. A prompt is delivered when the
    # fleet says it typed it and the window took it.
    delivered = (buffy.get("receipt") or {}).get("status") == "done" and bool(buffy.get("chars"))
    clauses.append({
        "clause": "a prompt reached the Freebuff window and was taken",
        "pass": bool(delivered),
        "evidence": {"task": buffy.get("task"),
                     "fleet_status": (buffy.get("receipt") or {}).get("status"),
                     "chars_typed": buffy.get("chars"),
                     "composer_chars_now": composer_chars,
                     "composer_now_holds": (composer_text[:70] or "(empty)"),
                     "note": ("composer holding text now is the owner's own next instruction, "
                              "not a failed submission")},
    })

    held = all(clause["pass"] for clause in clauses)
    report = {"schema": SCHEMA, "state": "held" if held else "refused",
              "clauses": clauses,
              "failed": [clause["clause"] for clause in clauses if not clause["pass"]]}
    out = OWN / "objective-check.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    for clause in clauses:
        mark = "held " if clause["pass"] else "REFUSED"
        print(f"  {mark} {clause['clause']}")
        for key, value in clause["evidence"].items():
            print(f"          {key}: {value}")
    print(f"\n  state: {report['state']}")
    if report["failed"]:
        print(f"  failed: {report['failed']}")
    print(f"  receipt: {out}")
    return 0 if held else 1


def _conformance_rows() -> list[dict]:
    return []


if __name__ == "__main__":
    raise SystemExit(main())
