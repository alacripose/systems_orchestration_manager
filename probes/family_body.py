"""The family body: a civilian sprite that carries the contour as the desk does.

## What was wrong, and why each fix is here

**1. The body blocked its own main thread.** `look()` called `cua-driver.exe` with
`subprocess.run` on a `QTimer` in the GUI thread. Every cursor poll froze the event loop while
a process spawned, so painting stalled mid-frame: the frame drew, the figure did not, and
visible text was cut off because the widget was never given a complete paint pass. A body must
never block the thread it draws on. Reads now run on a `QThreadPool` worker and deliver their
result through a signal, so the paint loop is never waiting on a subprocess.

**2. The frame cut content off.** The contour is drawn at `pad=1.5` while content was placed at
fixed coordinates that ran past the rails and into the corner band. Content now respects
`contourInk()` — the inset `ui/contour.js` publishes — and text lines are measured against the
ink box rather than the widget box, so nothing crosses the frame.

**3. Text was cut off.** Every string is now elided to the ink width and the bubble is clamped
inside the ink box, so a long line shortens instead of being clipped by the frame or the mask.

## Authorities, all read rather than restated

* `window.contour_region` masks the window (returns a QRegion — that is what `setMask` wants).
* `contour_path()` builds the paintable outline with `window.py`'s own arithmetic, because a
  QRegion is not a QPainterPath and `setClipPath(QRegion)` raises, painting nothing.
* `contour.json` `controls.plus` is the pinned button (`#dpi-up`).
* `ui/controls.css` `--control-t-fast` is the motion token, matched by `DESK_T_FAST_MS`.
* `interaction_grammar.available` decides which verbs the state permits, from the desk's own
  `CivilianDesk.operation()` row.
* `body_motion.search` chooses the pose by nearest-state search, never at random.
"""
from __future__ import annotations

import argparse
import datetime
import json
import math
import os
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(r"F:/Documents/popit-shell")
OWN = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(OWN))

from PySide6.QtCore import QObject, QPointF, QRectF, QRunnable, QSize, QThreadPool, QTimer, Qt, Signal
from PySide6.QtGui import QColor, QFont, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import QApplication, QMenu, QWidget

import presence_vector  # noqa: E402
from body_motion import energy_of, search  # noqa: E402
from interaction_grammar import available as grammar_available  # noqa: E402
from window import CORNER_PX, contour_region  # noqa: E402

CONTOUR = ROOT / "contour.json"
ROSTER = ROOT / "runlogs" / "toast" / "dialin.json"
CALLS = ROOT / "runlogs" / "toast" / "calls.json"
INPUT_DIR = ROOT / "runlogs" / "toast" / "bodies"
ACT_LOG = ROOT / "runlogs" / "toast" / "bodies" / "acts.jsonl"
DRIVER = pathlib.Path(r"C:/Users/ala/AppData/Local/Programs/Cua/cua-driver/bin/cua-driver.exe")

PROFILE_END = (
    (461.43, 634.0, 510.57, 634.0),
    (510.57, 634.0, 525.0, 612.17),
    (525.0, 612.17, 525.0, 537.83),
    (525.0, 537.83, 510.57, 516.0),
    (510.57, 516.0, 461.43, 516.0),
    (461.43, 516.0, 447.0, 537.83),
    (447.0, 537.83, 447.0, 612.17),
    (447.0, 612.17, 461.43, 634.0),
)
LOOP = (
    (461.43, 634.0), (510.57, 634.0), (525.0, 612.17), (525.0, 537.83),
    (510.57, 516.0), (461.43, 516.0), (447.0, 537.83), (447.0, 612.17),
)

GROUND = QColor("#0c0e11")
GOLD = QColor("#f0c454")
BONE = QColor("#e8e3d8")
DIM = QColor("#6b6f76")
RED = QColor("#b4463c")
MATERIAL = QColor(255, 255, 255, 12)

# Read from ui/contour-theme.css and ui/toast.css, not invented:
#   .contour-frame path { stroke: color-mix(in srgb, var(--popit-primary, #b08d57) 48%, transparent) }
#   --title / --emphasis: #e2c188      --line: rgba(176, 141, 87, 0.32)
#   --t-fast: 120ms                    cubic-bezier(0.22, 0.68, 0.28, 1)
PRIMARY = QColor("#b08d57")
TITLE = QColor("#e2c188")
LINE = QColor(176, 141, 87, 82)
FRAME_INK = QColor(PRIMARY.red(), PRIMARY.green(), PRIMARY.blue(), int(255 * 0.48))
FRAME_INK_LIVE = QColor(PRIMARY.red(), PRIMARY.green(), PRIMARY.blue(), int(255 * 0.62))
EASE_OUT = (0.22, 0.68, 0.28, 1.0)
LIFT = -1.0

DESK_T_FAST_MS = 120
CREATE_NO_WINDOW = 0x08000000
CORNER_BAND_X = 16.38
CORNER_BAND_Y = 23.48

WIDTH, HEIGHT = 176, 208
# How many body-widths of screen a lane may be offset from the right edge. Bounded so a long
# roster still lands on the screen; four lanes need three gaps.
LANE_SLOTS = 6
# Empty screen between two neighbouring lanes. Roam is bounded by half of this, so a body can
# wander around its own slot but can never enter the strip that belongs to the next lane.
GAP = 30
# Roles a press can actually change something in. A Window, Group, Document or Pane exposes the
# Invoke pattern and does nothing when invoked, so pressing one is a no-op that still reports as a
# delivered act.
CONTROL_ROLES = {"button", "pushbutton", "link", "hyperlink", "menuitem", "tabitem", "checkbox",
                 "radiobutton", "combobox", "edit", "listitem", "slider", "spinner"}
# The pinned family button's accessible name on the desk surface.
PINNED_NAME = "Pin"
# Applications whose window contents are a web view. Injected events are discarded by Chromium as
# untrusted there, so a press aimed at one is delivered and does nothing — measured in
# `probes/body_control_state.py` and `probes/body_route_check.py`.
WEB_HOSTS = ("msedge", "chrome", "chromium", "firefox", "brave", "opera", "vivaldi",
             "electron", "freebuff", "discord", "slack", "code")
FONT_PX = 9

# Body types. A type is proportions of the ink box, never pixels, because the ink box is what the
# contour publishes: a fixed pixel would cross the frame at another size. `body_types.py` holds
# the same table with the receipts; this is the copy the body draws from so a body has no import
# cycle with its own probe.
BODY_TYPES = {
    "sprite": {"head": 0.30, "torso": 0.42, "width": 0.55, "legs": 0.22,
               "pin_size": 0.62, "eyes": True, "label": "civilian sprite",
               # A person breathes slowly and evenly.
               "cadence": 0.6, "lift": 1.0, "sway": 0.0},
    "drone": {"head": 0.0, "torso": 0.30, "width": 0.86, "legs": 0.16,
              "pin_size": 0.42, "eyes": False, "label": "probe drone",
              "hull": 0.34, "struts": 4,
              # A machine hovers: a fast, small, steady lift with a lateral sway, and no breathing.
              "cadence": 1.6, "lift": 0.5, "sway": 1.4},
    "courier": {"head": 0.22, "torso": 0.50, "width": 0.42, "legs": 0.26,
                "pin_size": 0.50, "eyes": True, "label": "courier", "packet": True,
                # A courier is impatient: quick shallow breaths, a little shift of weight.
                "cadence": 1.1, "lift": 0.8, "sway": 0.6},
    "ear": {"head": 0.0, "torso": 0.26, "width": 0.78, "legs": 0.10,
            "pin_size": 0.36, "eyes": False, "label": "ear", "dish": True,
            # An ear leans toward what it hears: very slow, wide arc, almost no vertical.
            "cadence": 0.35, "lift": 0.3, "sway": 2.2},
}

LANE_FOR = {"lattice": "sprite", "buffy": "courier", "qwen": "ear", "alacrity": "drone"}

# The pinned control's own numbers, from contour.json controls.plus.
PIN_PADDING = 4.0
PIN_RADIUS = 0.0


def load_shape() -> dict:
    return json.loads(CONTOUR.read_text(encoding="utf-8"))


def pinned(shape: dict) -> dict:
    return dict((shape.get("controls") or {}).get("plus") or {})


def ink_inset(shape: dict, width: float, height: float) -> tuple[float, float]:
    """`contourInk` from ui/contour.js: the inset a drawn string keeps inside its contour."""
    inset = min(1.5, width / 6, height / 6)
    box_w = max(2.0, width - 2 * inset)
    box_h = max(2.0, height - 2 * inset)
    scale = min(CORNER_PX / CORNER_BAND_Y, box_h / 3 / CORNER_BAND_Y, box_w / 3 / CORNER_BAND_X)
    return max(3.0, round(CORNER_BAND_X * scale + 2)), 3.0


def contour_path(width: float, height: float, shape: dict, pad: float = 1.5) -> QPainterPath:
    """The family contour as a paintable path, by window.py's arithmetic."""
    inset = min(pad, width / 6, height / 6)
    box_w = max(2.0, width - 2 * inset)
    box_h = max(2.0, height - 2 * inset)
    scale = min(CORNER_PX / CORNER_BAND_Y, box_h / 3 / CORNER_BAND_Y,
                box_w / 3 / CORNER_BAND_X)
    right = inset + box_w
    bottom = inset + box_h
    corners = {
        "BL": (inset - shape["left"] * scale, bottom - shape["bottom"] * scale),
        "BR": (right - shape["right"] * scale, bottom - shape["bottom"] * scale),
        "TR": (right - shape["right"] * scale, inset - shape["top"] * scale),
        "TL": (inset - shape["left"] * scale, inset - shape["top"] * scale),
    }
    owner = ("BL", "BR", "BR", "TR", "TR", "TL", "TL", "BL")
    loop = []
    for index, point in enumerate(LOOP):
        tx, ty = corners[owner[index]]
        loop.append((point[0] * scale + tx, point[1] * scale + ty))

    path = QPainterPath()
    path.moveTo(*loop[0])
    for index, segment in enumerate(shape["segments"]):
        sx, sy, ex, ey = PROFILE_END[index]
        dsx, dsy = loop[index]
        dex, dey = loop[(index + 1) % len(loop)]
        c1 = (dsx + (segment[0] - sx) * scale, dsy + (segment[1] - sy) * scale)
        c2 = (dex + (segment[2] - ex) * scale, dey + (segment[3] - ey) * scale)
        path.cubicTo(c1[0], c1[1], c2[0], c2[1], dex, dey)
    path.closeSubpath()
    return path


def roster_row(civilian: str) -> dict:
    try:
        payload = json.loads(ROSTER.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    return next((row for row in payload.get("civilians", [])
                 if row.get("id") == civilian), {})


def open_call(civilian: str) -> dict:
    try:
        payload = json.loads(CALLS.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    return next((row for row in payload.get("calls", [])
                 if row.get("agent_id") == civilian and row.get("state") == "open"), {})


# The body probes *through* a civilian driver, not around it. `probes/civilian_driver.py` is the
# attested lane: it wraps the same driver calls, stamps each reading with a BLAKE3 digest, and
# writes a `popit.drone-reading/1` receipt under `runlogs/toast/drones/`. Calling `cua-driver`
# straight from the body bypassed that lane, so a body could read and press with no receipt —
# which is the descope the objective names when it says the body probes through civilian drivers.
#
# The two direct-call helpers that used to sit above (`driver` and `driver_tool`) are removed rather
# than left unused, so a later edit cannot pick one up and quietly route around the lane again.
CIVILIAN_DRIVER = OWN / "civilian_driver.py"


def lane(*args: str, timeout: int = 60) -> dict:
    """Ask the civilian driver lane for a reading, and read its receipt.

    The lane is the authority for what a body may do, so the body sends it a task and takes the
    answer back rather than deciding on its own. A refusal from the lane is reported as a refusal,
    never smoothed into an empty reading.
    """
    try:
        done = subprocess.run([sys.executable, str(CIVILIAN_DRIVER), *args],
                              capture_output=True, text=True, timeout=timeout,
                              creationflags=CREATE_NO_WINDOW,
                              cwd=str(CIVILIAN_DRIVER.parent))
    except (OSError, subprocess.SubprocessError):
        return {"refused": "lane-unreached"}
    if done.returncode not in (0, 2):
        return {"refused": "lane-exit", "detail": (done.stderr or "")[:200]}
    try:
        summary = json.loads(done.stdout or "{}")
    except json.JSONDecodeError:
        return {"refused": "lane-shape", "detail": (done.stdout or "")[:200]}
    receipt = pathlib.Path(str(summary.get("receipt") or ""))
    if not receipt.is_file():
        return {"refused": "lane-receipt-absent", "detail": str(receipt)}
    try:
        payload = json.loads(receipt.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"refused": "lane-receipt-unreadable"}
    reading = payload.get("reading") or {}
    return {**reading, "receipt": str(receipt),
            "reading_digest": payload.get("reading_digest"),
            "schema": payload.get("schema")}


def verify_target(target: dict, civilian: str = "lattice") -> dict:
    """Ask the driver to verify the press target exists, deterministically.

    `verify_state` polls the driver's own predicates and answers `satisfied`, `refused` or
    `unknown` with a reason. That is stronger than my own before-and-after comparison, which
    produced four wrong answers in this session by watching the wrong fields.

    The answers differ by host in a way worth carrying rather than hiding: on a native window it
    returns `satisfied` with `stable: true` in a couple of hundred milliseconds, and on the desk it
    returns `unknown` with `unknown_reason: "untrusted_source"` after six seconds. So a body can now
    say *why* a press would be discarded — the driver told it.
    """
    if not target.get("pid") or not target.get("window_id"):
        return {"status": "unknown", "unknown_reason": "no-target"}
    expect = [{"element": {"selector": {"label_contains": str(target.get("name") or "")},
                           "exists": True}}] if target.get("name") else \
             [{"window": {"exists": True}}]
    answer = lane("--civilian", civilian, "--task", "verify",
                  "--pid", str(target["pid"]),
                  "--window-id", str(target["window_id"]),
                  "--expect", json.dumps(expect), timeout=90)
    reasons = sorted({str(entry.get("unknown_reason"))
                      for entry in answer.get("predicates") or []
                      if entry.get("unknown_reason")})
    return {"status": answer.get("status"), "stable": answer.get("stable"),
            "unknown_reasons": reasons,
            "samples": answer.get("samples"), "elapsed_ms": answer.get("elapsed_ms"),
            "receipt": answer.get("receipt"), "reading_digest": answer.get("reading_digest")}


def act(target: dict, civilian: str = "lattice") -> dict:
    """Press one element through the civilian driver lane, and record the receipt.

    The lane, not the body, decides what a lawful press is: it takes the pid, window id and the
    snapshot-proven element, calls the driver in background mode, and writes a
    `popit.drone-reading/1` receipt. The body's own record is a copy of that answer, so a press
    always points at the signed receipt rather than at the body's word for it.
    """
    if not target.get("pid") or not target.get("window_id"):
        return {"schema": "popit.body-act/1", "ok": False,
                "refused": "press-needs-a-window",
                "why": "an element with no window is not addressable"}
    if target.get("element_index") is None and not target.get("element_token"):
        return {"schema": "popit.body-act/1", "ok": False,
                "refused": "press-needs-an-element",
                "why": "pressing with no verified element would be a blind click"}
    args = ["--civilian", civilian, "--task", "press",
            "--pid", str(target["pid"]), "--window-id", str(target["window_id"])]
    # Send role and name, not just the index. The lane re-walks the tree at press time because an
    # element token is only valid for the snapshot it came from: reusing an older one is refused
    # with `stale_element_token`, which is how the first version of this press failed while
    # reporting that it had been attempted. Naming the element lets the fresh walk find it again.
    if target.get("role"):
        args += ["--role", str(target["role"])]
    if target.get("name"):
        args += ["--name", str(target["name"])]
    if target.get("element_index") is not None:
        args += ["--element-index", str(target["element_index"])]
    if target.get("element_token"):
        args += ["--element-token", str(target["element_token"])]
    if target.get("snapshot_id"):
        args += ["--snapshot-id", str(target["snapshot_id"])]
    answer = lane(*args, timeout=90)
    # Carry the driver's own verdict on the target, not only its verdict on the dispatch. A press
    # can be delivered and discarded — measured — and the driver will say so here by returning
    # `unknown` with `untrusted_source` for a web-hosted control, versus `satisfied` for a native
    # one. Recording both means a reader can tell "the act was dispatched" from "the target is a
    # place an act can land", which are different claims and were conflated for several rounds.
    verdict = verify_target(target, civilian)
    receipt = {"schema": "popit.body-act/1", "at": ISO_NOW(), "target": target,
               "lane": answer, "ok": bool(answer.get("ok")),
               "route": answer.get("route"), "effect": answer.get("effect") or "unverified",
               "verified": verdict.get("status"),
               "verify_reasons": verdict.get("unknown_reasons") or [],
               "verify_receipt": verdict.get("receipt") or "",
               "lane_receipt": answer.get("receipt") or "",
               "reading_digest": answer.get("reading_digest") or ""}
    try:
        ACT_LOG.parent.mkdir(parents=True, exist_ok=True)
        with open(ACT_LOG, "a", encoding="utf-8") as handle:
            handle.write(json.dumps(receipt) + "\n")
    except OSError:
        pass
    return receipt


def ISO_NOW() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")


def frame_for(civilian: str, presence: dict, call: dict, cursor: dict | None,
              controller: str = "agent") -> dict:
    return {
        "schema": "popit.body-input/1",
        "at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "body": civilian,
        "controller": f"{controller}:{civilian}",
        "intent": {"kind": "attend" if cursor else "idle", "to": call.get("id") or ""},
        "attention": {"x": (cursor or {}).get("x"), "y": (cursor or {}).get("y")},
        "speech": {"text": "", "phase": "listening" if call.get("listening") else "idle"},
        "state": {"presence": "live" if presence.get("visible") else "stale",
                  "presence_reason": presence.get("reason", ""),
                  "call": call.get("id", "")},
    }


# --------------------------------------------------------------------------------------
# Off-thread reads. A body must never call subprocess.run on the thread it paints from.
# --------------------------------------------------------------------------------------

class _Signals(QObject):
    cursor = Signal(object)   # {"x": int, "y": int} or None
    windows = Signal(object)  # list of window rows
    act = Signal(object)      # receipt from a driver act


def emit(signal, payload) -> None:
    """Emit on a worker's signal, and stay quiet if the body closed first.

    A probe runs on a worker pool while the window it reports to can be closed at any moment, and
    emitting then raises `RuntimeError: Signal source has been deleted` inside the Qt event loop —
    a traceback per probe, printed while the process is shutting down. The reading is already on
    disk, so there is nothing to report: a closed body has no one to tell.
    """
    try:
        signal.emit(payload)
    except RuntimeError:
        pass


class CursorProbe(QRunnable):
    """Read the pointer on a worker thread and emit the answer."""

    def __init__(self, signals: _Signals, civilian: str = "lattice") -> None:
        super().__init__()
        self.signals = signals
        self.civilian = civilian
        self.setAutoDelete(True)

    def run(self) -> None:
        # The cursor read goes through the lane for the same reason the window read does: a body
        # reading the machine should leave a receipt it can be held to.
        step = lane("--civilian", self.civilian, "--task", "cursor", timeout=45)
        if isinstance(step.get("x"), (int, float)):
            emit(self.signals.cursor, {"x": int(step["x"]), "y": int(step["y"])})
        else:
            emit(self.signals.cursor, None)


class DesktopProbe(QRunnable):
    """Read the desktop on a worker thread: what is on screen and which window has focus.

    The body is meant to see the machine it lives on, and until now it only knew where the
    pointer was. `list_windows` answers the rest, and it must be read off-thread for the same
    reason the cursor is: a driver call on the paint thread freezes the frame.

    The reading is bounded to what a body needs — how many windows are up, and the title of the
    frontmost one — rather than the whole tree, because a receipt that carries every window is a
    receipt nobody reads.
    """

    def __init__(self, signals: _Signals, civilian: str = "lattice") -> None:
        super().__init__()
        self.signals = signals
        self.civilian = civilian
        self.setAutoDelete(True)

    def run(self) -> None:
        # The whole read goes through the civilian driver lane, so every window list and control
        # tree this body acts on carries a `popit.drone-reading/1` receipt with its digest.
        answer = lane("--civilian", self.civilian, "--task", "windows", timeout=60)
        if answer.get("refused"):
            emit(self.signals.windows, {"count": 0, "refused": answer["refused"],
                                       "invokable": []})
            return
        rows = [row for row in (answer.get("windows") or [])
                if isinstance(row, dict) and row.get("on_screen")]
        if not rows:
            emit(self.signals.windows, {"count": 0, "front": "", "refused": "windows-empty",
                                       "invokable": [], "receipt": answer.get("receipt")})
            return
        rows.sort(key=lambda row: row.get("z_index") or 0, reverse=True)
        # Prefer a family surface with a real control tree over whatever happens to be frontmost.
        # The body's own window is a Qt surface with one element, so acting on the front row meant
        # the body could only ever press itself. The toast is the desk's own window and carries
        # the roster, so it is the right place for a press to land.
        def rank(row):
            title = str(row.get("title") or "")
            # The lane emits `app`; the raw driver emits `app_name`. Reading only the raw name
            # meant every row ranked as "other" whenever the body went through the lane.
            app = str(row.get("app") or row.get("app_name") or "").lower()
            if any(web in app for web in WEB_HOSTS):
                return 3
            if "popit toast" in title.lower():
                return 3
            # Prefer a window this body has found controls in. The count is keyed by pid and pruned
            # to the pids currently on screen before ranking, because a stale entry kept every lane
            # pointed at `nvcplui.exe` after the NVIDIA panel closed: all four bodies reported 0
            # elements while windows with hundreds sat on the desktop.
            known = getattr(self, "controls_seen", {}) or {}
            if int(known.get(str(row.get("pid")), 0)) > 0:
                return 0
            if "pythonw" in app:
                return 1
            return 2

        rows.sort(key=lambda row: (rank(row), -(row.get("z_index") or 0)))
        # Never aim at a body window — not this one and not a sibling's. A body window is a small
        # Qt surface with one element, and picking it means the family's bodies press each other
        # instead of the machine: measured as every lane targeting `python3.13.exe` 176x208 with
        # one element. Geometry identifies them without any cross-process bookkeeping, because
        # every body is exactly WIDTH by HEIGHT by construction.
        def is_body_window(row):
            bounds = row.get("bounds") or {}
            return (int(bounds.get("width") or 0) == WIDTH
                    and int(bounds.get("height") or 0) == HEIGHT)

        usable = [row for row in rows if not is_body_window(row)]
        if usable:
            rows = usable
        # Drop control counts for windows that are no longer on screen. A remembered pid outlived
        # its window and pinned every lane to a dead target.
        if getattr(self, "controls_seen", None):
            live_pids = {str(row.get("pid")) for row in rows}
            self.controls_seen = {pid: count for pid, count in self.controls_seen.items()
                                  if pid in live_pids}
        front = rows[0]
        # A cold start has no counts, so the ranking falls back to app names and picks a window with
        # no controls: measured as every lane aiming at the driver's own overlay
        # (`Cua.AgentCursorOverlay.default`, zero elements). Walk the candidates until one has
        # controls, and do not stop at the first three — a desktop can hold several control-free
        # shell windows before the first real application.
        if not (getattr(self, "controls_seen", {}) or {}).get(str(front.get("pid"))):
            for candidate in rows[:6]:
                if any(web in str(candidate.get("app") or candidate.get("app_name")
                                  or "").lower() for web in WEB_HOSTS):
                    continue
                probe = lane("--civilian", self.civilian, "--task", "state",
                             "--pid", str(candidate.get("pid")),
                             "--window-id", str(candidate.get("window_id")), timeout=60)
                found = int(probe.get("invokable_count") or len(probe.get("invokable") or []))
                if not hasattr(self, "controls_seen") or self.controls_seen is None:
                    self.controls_seen = {}
                self.controls_seen[str(candidate.get("pid"))] = found
                if found:
                    front = candidate
                    break
        reading = {"count": len(rows),
                   "front": str(front.get("title") or "")[:64],
                   "front_app": str(front.get("app") or front.get("app_name") or "")[:32],
                   "fields": sorted(front),
                   "window": {"pid": front.get("pid"),
                              "window_id": front.get("window_id"),
                              "title": str(front.get("title") or "")[:64]},
                   "invokable": []}
        # Walk the front window's tree so the pinned button has a verified target to press. The
        # same read that says what the body can see therefore also says what it can act on, and a
        # press with no invokable element is refused by name instead of clicking blind.
        try:
            state = lane("--civilian", self.civilian, "--task", "state",
                         "--pid", str(front.get("pid")),
                         "--window-id", str(front.get("window_id")), timeout=60)
            # The lane already walked the tree and named what in it can be invoked, so the body
            # takes its answer rather than parsing the driver's shape itself. One lane decides
            # what a target is, which is what keeps a press and a reading from disagreeing.
            reading["invokable"] = state.get("invokable") or []
            reading["snapshot_id"] = state.get("snapshot_id") or ""
            reading["elements"] = state.get("elements") or 0
            reading["tree_receipt"] = state.get("receipt") or ""
            # Remember how many controls this window had, so the next read prefers a window that is
            # known to hold controls over one that merely has a native app name.
            if not hasattr(self, "controls_seen") or self.controls_seen is None:
                self.controls_seen = {}
            self.controls_seen[str(front.get("pid"))] = int(state.get("invokable_count")
                                                             or len(reading["invokable"]))
        except Exception:  # noqa: BLE001 - sight is worth having even when the tree is unreadable
            reading["invokable"] = []
        emit(self.signals.windows, reading)


class ActProbe(QRunnable):
    """Press a target on the desktop through the attested driver, off the paint thread.

    The body draws the pinned button from `contour.json` `controls.plus`, and until now pressing it
    did nothing: the silhouette was honest and the act was missing. The objective asks the body to
    probe the Windows machine through civilian drivers with that pinned button, so the press has to
    become a real act with a receipt rather than a widget toggling a variable.

    Two rules, both learned in this session:

      * **never on the paint thread** — a driver call in the GUI thread froze the frame, which is
        what made the body appear to draw nothing;
      * **never steal focus** — the click goes through the UIA Invoke pattern in background mode,
        so it needs no cursor move and no foreground swap. A guessed foreground click would
        interrupt the owner mid-sentence.
    """

    def __init__(self, signals: "_Signals", target: dict, civilian: str = "lattice") -> None:
        super().__init__()
        self.signals = signals
        self.target = target
        self.civilian = civilian
        self.setAutoDelete(True)

    def run(self) -> None:
        ran = act(self.target, self.civilian)
        try:
            emit(self.signals.act, ran)
        except RuntimeError:
            # The window closed while the act was in flight; the receipt on disk is the record.
            pass


class FamilyBody(QWidget):
    def __init__(self, civilian: str, body_type: str = "") -> None:
        super().__init__(None, Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool
                         | Qt.NoDropShadowWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.setAttribute(Qt.WA_ShowWithoutActivating, True)
        self.resize(WIDTH, HEIGHT)

        self.civilian = civilian
        # A body type changes the silhouette and nothing else: the contour, the pinned button and
        # the motion token stay the authorities, so a drone still reads as a family surface. An
        # unknown type falls back to the sprite rather than leaving the civilian bodiless.
        self.body_type = body_type or LANE_FOR.get(civilian, "sprite")
        self.type_spec = BODY_TYPES.get(self.body_type) or BODY_TYPES["sprite"]
        self.shape = load_shape()
        self.button = pinned(self.shape)
        self.row = roster_row(civilian)
        self.presence = presence_vector.show()
        self.vector = list(self.presence.get("state", {}).get("vector") or [])
        self.call = open_call(civilian)
        self.cursor: dict | None = None
        self.frame: dict = {}
        self.verbs: list[str] = ["withdraw"]
        self.operation_state = "unknown"
        self.pose = "rest"
        self.pose_cost = 0.0
        self.pool = QThreadPool.globalInstance()
        self.pool.setMaxThreadCount(2)
        self.signals = _Signals()
        self.signals.cursor.connect(self.on_cursor)
        self.signals.windows.connect(self.on_windows)
        self.signals.act.connect(self.on_act)
        self.cursor_busy = False
        self.windows_busy = False
        self.act_busy = False
        self.last_act: dict = {}
        # What the body can currently see. A body that reports nothing about its own machine is
        # a sprite, not a probe.
        self.sight: dict = {"count": 0, "front": "", "front_app": "",
                            "refused": "not-yet-read", "invokable": []}

        try:
            import civilian_features  # noqa: PLC0415
            self.civilians = civilian_features.CivilianDesk()
        except Exception:  # noqa: BLE001 - an unreadable desk offers no work
            self.civilians = None

        self.clip_path = QPainterPath()
        self.frame_path = QPainterPath()
        self.ink = (3.0, 3.0)

        screen = QApplication.primaryScreen().availableGeometry()
        self.floor = screen.bottom() - HEIGHT + 4
        self.left_edge = screen.left() + 16
        self.right_edge = screen.right() - WIDTH - 16
        # Each lane stands in its own spot. Every body used `self.right_edge`, so four bodies that
        # were genuinely running all sat at the same pixel and looked like one: measured by
        # `probes/bodies_windows.py` as four windows at (1727,827) with only z-order between them.
        #
        # The slot is the lane's index in a fixed order rather than a hash of its name, because a
        # hash can collide and then two lanes share a pixel again — the exact fault being fixed.
        # An unknown lane takes the slot its name maps to, which is stable across restarts.
        known = list(LANE_FOR)
        slot = known.index(civilian) if civilian in known else len(known) + (
            sum(ord(character) for character in civilian) % max(1, LANE_SLOTS - len(known)))
        slot = slot % LANE_SLOTS
        self.home = max(screen.left() + 8,
                        self.right_edge - slot * (WIDTH + GAP))
        # How far a body may wander from its own spot. Half a body-width keeps two lanes from
        # overlapping even when both walk toward each other.
        # Roam is bounded by the gap, not by half a body. Lanes sit `WIDTH + 30` apart, so a body
        # allowed to drift `WIDTH // 2` toward a neighbour can close the gap entirely: measured at
        # (1315) (1567) (1682) with two windows 115 px apart and 176 px wide, overlapping, and
        # `separately_visible=False` on the capture. Each body may wander into the empty space
        # around its own slot but never into the strip that belongs to the next lane.
        self.roam = max(8, GAP // 2)
        self.move(self.home, self.floor)

        self.phase = 0.0
        self.facing = -1
        self.said = ""
        self.said_left = 0
        self.steps = 0

        INPUT_DIR.mkdir(parents=True, exist_ok=True)
        self.mask()

        # One timer drives the animation. Painting never waits for a subprocess.
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.tick)
        self.timer.start(max(16, DESK_T_FAST_MS // 4))

        self.watch = QTimer(self)
        self.watch.timeout.connect(self.refresh)
        self.watch.start(1000)

        self.eyes = QTimer(self)
        self.eyes.timeout.connect(self.request_cursor)
        self.eyes.start(400)

        # The desktop read is slower than the pointer, so it runs less often.
        self.sight_timer = QTimer(self)
        self.sight_timer.timeout.connect(self.request_windows)
        self.sight_timer.start(2500)

        font = QFont()
        font.setPixelSize(FONT_PX)
        self.setFont(font)

    # -- contour authority -------------------------------------------------
    def mask(self) -> None:
        self.clip_region = contour_region(self.width(), self.height(), self.shape, pad=0.5)
        self.clip_path = contour_path(self.width(), self.height(), self.shape, pad=0.5)
        self.frame_path = contour_path(self.width(), self.height(), self.shape, pad=1.5)
        try:
            self.setMask(self.clip_region)
        except Exception as error:  # noqa: BLE001
            sys.stderr.write(f"body mask failed: {type(error).__name__}: {error}\n")
        self.ink = ink_inset(self.shape, self.width(), self.height())

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        self.mask()

    # -- the ink box: nothing drawn outside it -----------------------------
    def ink_rect(self) -> QRectF:
        x, y = self.ink
        return QRectF(x, y, max(1.0, self.width() - 2 * x),
                      max(1.0, self.height() - 2 * y))

    # -- controller seam ---------------------------------------------------
    def refresh(self) -> None:
        was = self.presence.get("visible")
        self.presence = presence_vector.show()
        self.vector = list(self.presence.get("state", {}).get("vector") or [])
        self.call = open_call(self.civilian)
        self.frame = frame_for(self.civilian, self.presence, self.call, self.cursor)
        self.refresh_verbs()
        try:
            (INPUT_DIR / f"{self.civilian}.input.json").write_text(
                json.dumps({**self.frame, "verbs": self.verbs,
                            "operation_state": self.operation_state,
                            "sight": self.sight}, indent=2) + "\n",
                encoding="utf-8")
        except OSError:
            pass
        if was and not self.presence.get("visible"):
            self.say("withdrawn", 200)
        elif not was and self.presence.get("visible"):
            self.say("on the line", 120)

    def refresh_verbs(self) -> None:
        operation = {"state": "", "work_allowed": False, "contract_state": "absent"}
        if self.civilians is not None:
            try:
                answer = self.civilians.operation(self.civilian, "stand by",
                                                  call=self.call.get("id", ""))
                operation = {"state": answer.get("state") or "",
                             "work_allowed": bool(answer.get("work_allowed")),
                             "contract_state": answer.get("contract_state") or "absent"}
            except Exception:  # noqa: BLE001
                pass
        self.operation_state = operation["state"] or "normal"
        world = {"can_speak": operation["state"] != "terminal",
                 "work_allowed": operation["work_allowed"],
                 "contract": operation["contract_state"],
                 "weapon": False, "other_hostile": False,
                 "other_kind": "human", "venue": ""}
        try:
            self.verbs = grammar_available(world)
        except Exception:  # noqa: BLE001
            self.verbs = ["withdraw"]

    def request_cursor(self) -> None:
        """Queue a cursor read; never run one here."""
        if self.cursor_busy:
            return
        self.cursor_busy = True
        self.pool.start(CursorProbe(self.signals, self.civilian))

    def on_cursor(self, spot) -> None:
        self.cursor_busy = False
        if spot:
            self.cursor = spot
            self.facing = 1 if spot["x"] >= self.x() + WIDTH / 2 else -1

    def request_windows(self) -> None:
        """Queue a desktop read; never run one on the paint thread."""
        if self.windows_busy:
            return
        self.windows_busy = True
        self.pool.start(DesktopProbe(self.signals, self.civilian))

    def on_windows(self, sight) -> None:
        self.windows_busy = False
        if not isinstance(sight, dict):
            return
        self.sight = sight
        # A blind body is a fault, and it must be visible as one. The driver daemon died during
        # this session and every body reported `windows-empty` while its process stayed healthy —
        # four bodies appearing fine and seeing nothing. So going blind says so out loud, once per
        # transition, instead of only writing a zero into a frame nobody reads.
        blind = not int(sight.get("count") or 0)
        if blind and not getattr(self, "was_blind", False):
            self.was_blind = True
            self.say(f"blind · {str(sight.get('refused'))[:28]}", 200)
        elif not blind and getattr(self, "was_blind", False):
            self.was_blind = False
            self.say(f"sighted · {sight.get('count')} windows", 140)
        # A body notices when what it is watching changes, and says so once rather than on
        # every read: the title is the only part worth telling the room about.
        title = str(sight.get("front") or "")
        if title and title != getattr(self, "noticed", ""):
            self.noticed = title
            self.say(str(sight.get("front_app") or "desk") + " · " + title[:34], 150)

    # -- motion: search, never roll ----------------------------------------
    def choose_pose(self) -> None:
        intent = "speak" if self.said_left > 0 else ("attend" if self.cursor else "idle")
        if self.steps > 0:
            intent = "walk"
        presence = "live" if self.presence.get("visible") else "stale"
        distance = None
        if self.cursor:
            dx = self.cursor["x"] - (self.x() + WIDTH / 2)
            dy = self.cursor["y"] - (self.y() + HEIGHT / 2)
            distance = math.hypot(dx, dy)
        energy = energy_of(moved_recently=self.steps > 0, speaking=self.said_left > 0)
        chosen = search(intent=intent, distance=distance, presence=presence, energy=energy)
        self.pose = chosen["pose"]
        self.pose_cost = chosen["cost"]

    def tick(self) -> None:
        self.choose_pose()
        x, y = self.x(), self.y()
        if self.pose in ("walk", "turn"):
            self.phase += 0.9
            self.steps += 1
            x += self.facing * 3
            # Walk within this lane's own stretch of the screen, not the whole screen. The bounds
            # used to be `left_edge` and `right_edge` for every body, so a walking body was
            # dragged back to the shared edge every tick and four running bodies collapsed onto
            # one pixel: `bodies_windows.py` measured (1334,827), (1326,827), (1342,827) — three
            # lanes eight pixels apart because each was clamped to the same edge.
            low = max(self.left_edge, self.home - self.roam)
            high = min(self.right_edge, self.home + self.roam)
            if x <= low:
                x, self.facing = low, 1
            elif x >= high:
                x, self.facing = high, -1
            y = self.floor
        elif self.pose in ("sit", "rest"):
            self.phase += 0.22
            self.steps = 0
            y = self.floor + 3
        elif self.pose == "withdraw":
            self.phase += 0.08
            self.steps = 0
            y = self.floor + 8
        else:
            # The resting cadence belongs to the type, so a drone hovers fast and shallow while an
            # ear leans slowly and wide. Every pose advanced `phase` by its own fixed amount, which
            # made four body types animate in step — the same rhythm in four silhouettes.
            self.phase += 0.2 * float(self.type_spec.get("cadence", 1.0))
            self.steps = 0
            y = self.floor
        self.move(int(x), int(y))
        if self.said_left > 0:
            self.said_left -= 1
        self.update()

    def say(self, text: str, ticks: int = 110) -> None:
        self.said = text
        self.said_left = ticks

    # -- surface: three layers, all inside the ink -------------------------
    def paintEvent(self, _event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing, True)
        ink_area = self.ink_rect()
        live = bool(self.presence.get("visible"))
        ink = BONE if live else QColor(120, 124, 130, 150)
        accent = GOLD if live else RED

        painter.setClipPath(self.clip_path)
        if live:
            painter.fillPath(self.clip_path, MATERIAL)

        self.draw_text(painter, ink_area, ink, accent)

        if self.vector:
            painter.setPen(QPen(accent, 1.2))
            for index, value in enumerate(self.vector[:8]):
                y = ink_area.top() + 16 + index * 4.0
                half = min(ink_area.width() / 2 - 4, 5.0 + value * 8.0)
                cx = ink_area.center().x()
                painter.drawLine(QPointF(cx - half, y), QPointF(cx + half, y))

        self.draw_figure(painter, ink_area, ink, accent, live)
        painter.setClipping(False)

        # The frame is the contour itself, stroked whole as a child layer, exactly as
        # ui/contour.js draws `.contour-frame`. It is not content and does not sit inside the
        # ink box: it traces the clip, so it is stroked after the content is done.
        painter.setPen(QPen(FRAME_INK if live else QColor(120, 124, 130, 90), 1.0))
        painter.setBrush(Qt.NoBrush)
        painter.drawPath(self.frame_path)

    def draw_figure(self, painter: QPainter, ink_area: QRectF,
                    ink: QColor, accent: QColor, live: bool) -> None:
        """The figure, built entirely from contour cards cut from the pinned baseline.

        Every part is a `contour_path` at its own size carrying the two layers the theme
        defines: a clipped material wash and a stroked `.contour-frame`. No bare ellipse and
        no rounded rectangle appears, because `contour.json` says of the pin: "a rectangular
        border on it is a second shape". A body drawn from circles would be that second shape
        repeated, so the parts are nine-slices too — the same card at five sizes.

        The lift comes from `controls.plus.motion`: `transform: translateY(-1px)` on hover,
        returning to rest while pressed. Here the pose supplies the transform, so a walking
        body lifts with its stride instead of inventing an animation curve.
        """
        # The lift is the pinned control's own motion — `translateY(-1px)` on hover — so it belongs
        # to every pose, not only a stride. It was gated on walk/turn, which left a resting body
        # with no vertical motion at all; the type's own amplitude then decides how much of it a
        # given silhouette shows.
        spec = self.type_spec
        type_lift = float(spec.get("lift", 1.0))
        amplitude = LIFT * type_lift * (1.0 if self.pose in ("walk", "turn") else 0.6)
        lift = math.sin(self.phase) * amplitude
        # A drone hovers and an ear leans; a person does not sway sideways when standing. The sway
        # rides the same phase as the lift so the motion is one gesture, not two animations.
        sway = math.sin(self.phase * 0.5) * float(spec.get("sway", 0.0))
        cx = ink_area.center().x() + sway
        top = ink_area.top() + 44 + lift
        bottom = ink_area.bottom() - 30
        span = max(24.0, bottom - top)
        # Proportions come from the body type, so a drone is wide and headless and a courier is
        # tall and narrow while both are the same contour card at different sizes.
        head_frac = float(spec.get("head", 0.30))
        head_h = min(26.0, span * head_frac) if head_frac > 0 else 0.0
        head_w = head_h * 0.92
        torso_h = max(18.0, span * float(spec.get("torso", 0.42)))
        torso_w = max(head_w * 1.18, ink_area.width() * float(spec.get("width", 0.55)))
        torso_w = min(torso_w, ink_area.width() - 4)
        body_top = top + head_h + (2 if head_h else 0)
        leg_h = max(8.0, span * float(spec.get("legs", 0.22)))
        torso_bottom = max(body_top + torso_h, bottom - leg_h)

        # ground shadow: the material layer of a flattened card, not an ellipse
        shadow = contour_path(torso_w * 1.5, 6, self.shape, pad=0.8)
        shadow.translate(cx - torso_w * 0.75, bottom - 2)
        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor(0, 0, 0, 90))
        painter.drawPath(shadow)

        def card(width: float, height: float, left: float, top_edge: float,
                 stroke: QColor, wash: QColor, stroke_w: float = 1.0) -> QPainterPath:
            path = contour_path(width, height, self.shape, pad=1.0)
            path.translate(left, top_edge)
            painter.setBrush(wash)
            painter.setPen(QPen(stroke, stroke_w))
            painter.drawPath(path)
            return path

        # head: a contour card, with the material wash inside it. A drone and an ear are headless,
        # so the card is skipped rather than drawn at zero height.
        if head_h > 0:
            head_left = cx - head_w / 2
            card(head_w, head_h, head_left, top, ink, GROUND, 1.3)

        # eyes: two small cards, the pinned control at the smallest readable size
        if spec.get("eyes", True) and head_h > 0:
            eye_size = max(4.0, head_h * 0.18)
            gaze = self.facing * 1.6
            for side in (-1, 1):
                card(eye_size, eye_size,
                     cx + side * head_w * 0.22 - eye_size / 2 + gaze,
                     top + head_h * 0.34,
                     accent if self.pose in ("speak", "turn") else ink,
                     accent if self.pose in ("speak", "turn") else QColor(0, 0, 0, 40),
                     0.9)

        # torso
        card(torso_w, torso_bottom - body_top, cx - torso_w / 2, body_top, ink, GROUND, 1.3)

        # the pinned button itself, at the pin's own padding and radius 0
        pin = contour_path(head_w * 0.62, head_w * 0.62, self.shape, pad=1.0)
        pin_left = cx - head_w * 0.31
        pin_top = torso_bottom - head_w * 0.72
        pin.translate(pin_left, pin_top)
        painter.setBrush(QColor(0, 0, 0, 40))
        painter.setPen(QPen(accent if self.pose in ("speak", "turn") else LINE, 1.0))
        painter.drawPath(pin)
        cross = head_w * 0.17
        painter.setPen(QPen(accent, 1.4))
        painter.drawLine(QPointF(cx - cross, pin_top + head_w * 0.31),
                         QPointF(cx + cross, pin_top + head_w * 0.31))
        painter.drawLine(QPointF(cx, pin_top + head_w * 0.31 - cross * 0.9),
                         QPointF(cx, pin_top + head_w * 0.31 + cross * 0.9))

        # legs: thin contour cards, swinging from the pose rather than a wave
        leg_w = max(4.0, torso_w * 0.18)
        struts = int(spec.get("struts") or 2)
        if struts >= 4:
            # A drone stands on four short struts rather than two legs, which is the whole
            # visual difference between a machine and a person at this size.
            for offset in (-0.34, -0.16, 0.16, 0.34):
                card(leg_w * 0.8, leg_h, cx + torso_w * offset - leg_w * 0.4,
                     torso_bottom, ink, GROUND, 1.0)
        elif self.pose in ("walk", "turn"):
            swing = math.sin(self.phase) * 5.0
            for side, offset in ((-1, swing), (1, -swing)):
                card(leg_w, leg_h, cx + side * torso_w * 0.26 - leg_w / 2 + offset,
                     torso_bottom, ink, GROUND, 1.1)
        else:
            # A resting body still breathes. Both the leg swing and the body lift were gated on
            # walk/turn, so at rest every body was a still picture apart from an eye blink:
            # `body_anim_check.py` measured 82-140 changed pixels out of 36,608, a 0.2% flicker.
            # The motion token is not a walking animation, it is the cadence of the surface, so a
            # body that is standing still should keep its own slow rise and settle.
            breathe = math.sin(self.phase) * 1.2
            for side in (-1, 1):
                card(leg_w, leg_h + breathe, cx + side * torso_w * 0.26 - leg_w / 2,
                     torso_bottom - breathe, ink, GROUND, 1.1)

        # A drone carries a hull plate above the torso: the wide flattened card that reads as a
        # chassis. An ear carries a dish instead, so a listening lane is not mistaken for a walker.
        if spec.get("hull"):
            hull_w = min(ink_area.width() - 4, torso_w * 1.12)
            hull_h = max(5.0, span * float(spec["hull"]) * 0.34)
            card(hull_w, hull_h, cx - hull_w / 2,
                 body_top - hull_h - 1, accent if self.pose == "speak" else ink, GROUND, 1.2)
        if spec.get("dish"):
            dish_w = min(ink_area.width() - 4, torso_w * 1.2)
            dish_h = max(6.0, span * 0.12)
            card(dish_w, dish_h, cx - dish_w / 2,
                 body_top - dish_h - 1, accent if self.pose == "speak" else ink, GROUND, 1.2)
        if spec.get("packet"):
            packet_w = max(10.0, torso_w * 0.5)
            packet_h = max(8.0, span * 0.14)
            card(packet_w, packet_h, cx + torso_w * 0.34,
                 body_top + 3, accent, QColor(0, 0, 0, 40), 1.0)

    def draw_text(self, painter: QPainter, ink_area: QRectF,
                  ink: QColor, accent: QColor) -> None:
        """Text, in contour cards. A bubble is a surface, so it is a nine-slice as well.

        The frame cuts nothing because every box is built inside `ink_area`, and every string
        is elided to that box before it is drawn: a line that does not fit is shortened, never
        clipped, so the owner never sees a word cut in half by the contour.
        """
        metrics = painter.fontMetrics()

        def bubble(box: QRectF, text: str, stroke: QColor) -> None:
            if box.width() < 8 or box.height() < 6:
                return
            path = contour_path(box.width(), box.height(), self.shape, pad=1.0)
            path.translate(box.left(), box.top())
            painter.setBrush(GROUND)
            painter.setPen(QPen(stroke, 1.0))
            painter.drawPath(path)
            painter.setPen(QPen(ink if stroke != accent else accent, 1))
            painter.drawText(box.adjusted(5, 2, -5, -2), Qt.AlignCenter, text)

        if self.said and self.said_left > 0:
            text = metrics.elidedText(self.said, Qt.ElideRight, int(ink_area.width()) - 12)
            height = metrics.boundingRect(text).height() + 8
            bubble(QRectF(ink_area.left(), ink_area.top(), ink_area.width(), height),
                   text, accent)

        offered = [verb for verb in self.verbs if verb != "withdraw"][:5]
        if not offered:
            return
        label = metrics.elidedText(" · ".join(offered), Qt.ElideRight,
                                   int(ink_area.width()) - 12)
        height = metrics.boundingRect(label).height() + 8
        bubble(QRectF(ink_area.left(), ink_area.bottom() - height, ink_area.width(), height),
               label, accent)

    def press_pinned(self) -> dict:
        """Press the pinned button: queue the act, never run it here.

        The target is whatever the last desktop read found invokable, so the press lands on a
        verified element rather than a guessed coordinate. When nothing invokable is known the
        press is refused by name instead of clicking blind.
        """
        if self.act_busy:
            return {"refused": "act-in-flight"}
        target = self.invokable_target()
        if not target:
            self.say("no verified target to press", 120)
            return {"refused": "no-invokable-target"}
        self.act_busy = True
        self.pose = "turn"
        self.pool.start(ActProbe(self.signals, target, self.civilian))
        return {"state": "queued", "target": target}

    def invokable_target(self) -> dict:
        """The element the pinned button should press: a control, never a container.

        This took the first invokable entry from the tree walk, and the first entry is the
        **Window** — a container that exposes the Invoke pattern and does nothing when invoked.
        Measured by `probes/body_targets.py`: 12 invokable, 9 of them real controls, and the body
        pressed index 0. `effect: unverifiable` was honest about a press that could never have
        worked.

        So the choice is by role: a button or a link is a control, a Window or Group is a surface.
        Among controls, the pinned family button wins when it is present, because that is the
        control this body is drawn around.
        """
        rows = self.sight.get("invokable") or []
        controls = [row for row in rows if str(row.get("role") or "").lower() in CONTROL_ROLES]
        if not controls:
            return {}
        # The body is drawn from the pinned button, so pressing it is the act that matches the
        # silhouette. Fall back to the first control when this surface does not carry one.
        pinned_row = next((row for row in controls
                           if str(row.get("name") or "").strip().lower() == PINNED_NAME.lower()),
                          None)
        chosen = pinned_row or controls[0]
        return {"pid": (self.sight.get("window") or {}).get("pid"),
                "window_id": (self.sight.get("window") or {}).get("window_id"),
                "element_index": chosen.get("index"),
                "element_token": chosen.get("token") or "",
                "snapshot_id": self.sight.get("snapshot_id") or "",
                "role": chosen.get("role"), "name": chosen.get("name"),
                "pinned": chosen is pinned_row}

    def on_act(self, receipt) -> None:
        self.act_busy = False
        if not isinstance(receipt, dict):
            return
        self.last_act = receipt
        if receipt.get("ok"):
            self.say(f"pressed {(receipt.get('target') or {}).get('name') or 'target'}",
                     140)
        else:
            refusal = (receipt.get("result") or {})
            self.say(f"press refused · {str(refusal)[:28]}", 140)

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.LeftButton:
            # The pinned button is `contour.json` `controls.plus` — `#dpi-up`, radius 0. Pressing
            # it dispatches a real act through the driver off the paint thread, so the body probes
            # the machine instead of only drawing a control that looks pressable.
            self.press_pinned()
            return
        if event.button() == Qt.RightButton:
            menu = QMenu(self)
            menu.addAction(f"{self.civilian} · {self.row.get('number', '')}", lambda: None)
            menu.addAction(f"pose {self.pose} · cost {self.pose_cost}", lambda: None)
            menu.addAction(f"controller {self.frame.get('controller', '')}", lambda: None)
            menu.addAction(f"state {self.operation_state}", lambda: None)
            menu.addAction(f"sight {self.sight.get('count')} windows · "
                           f"{self.sight.get('front_app') or self.sight.get('refused')}",
                           lambda: None)
            menu.addSeparator()
            for verb in self.verbs:
                menu.addAction(f"offered · {verb}", lambda: None)
            menu.addSeparator()
            menu.addAction("Exit body", self.close)
            menu.exec(event.globalPosition().toPoint())


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--civilian", default="lattice")
    parser.add_argument("--body-type", default="", choices=("", *BODY_TYPES),
                        help="the silhouette; empty means the lane's own type")
    parser.add_argument("--probe", action="store_true")
    args = parser.parse_args(argv[1:])
    if args.probe:
        print(json.dumps({**frame_for(args.civilian, presence_vector.show(),
                                      open_call(args.civilian), None),
                          "body_type": args.body_type or LANE_FOR.get(args.civilian, "sprite")},
                         indent=2))
        return 0
    app = QApplication(sys.argv)
    body = FamilyBody(args.civilian, body_type=args.body_type)
    body.show()
    body.refresh()
    body.say(f"{args.civilian.title()} · {body.type_spec['label']}", 200)
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
