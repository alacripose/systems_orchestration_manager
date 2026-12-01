"""Lattice's call body: speaks on its own line, listens on the queue, and sees the screen.

This is the same sprite as lattice_body.py, with the call attached:

  * it reads `calls.json` for its own open call (`agent_id == "lattice"`);
  * anything on that call's queue becomes something it says, out loud, in its own
    spectrogram voice through `voice.py`, and it records a receipt;
  * it watches the owner cursor through the cua-driver and turns its head toward it;
  * it can read the screen's UIA text so it can actually answer what is on the desk.

Presence stays probe-gated: the body reads `presence_vector.show()` and withdraws visibly
and verbally when the probe goes stale. It does not assert presence itself.

    pythonw.exe probes/lattice_call_body.py
    python probes/lattice_presence_loop.py     (keeps presence live)
"""
from __future__ import annotations

import datetime
import json
import math
import pathlib
import random
import subprocess
import sys

from PySide6.QtCore import QPointF, QRectF, QTimer, Qt
from PySide6.QtGui import QColor, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import QApplication, QMenu, QWidget

ROOT = pathlib.Path(r"F:/Documents/popit-shell")
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

import presence_vector  # noqa: E402
import voice  # noqa: E402

CALLS = ROOT / "runlogs" / "toast" / "calls.json"
ROSTER = ROOT / "runlogs" / "toast" / "dialin.json"
VOICE_DIR = ROOT / "runlogs" / "toast" / "voice" / "lattice"
DRIVER = pathlib.Path(r"C:/Users/ala/AppData/Local/Programs/Cua/cua-driver/bin/cua-driver.exe")

GROUND = QColor("#0c0e11")
GOLD = QColor("#f0c454")
BONE = QColor("#e8e3d8")
DIM = QColor("#6b6f76")
RED = QColor("#b4463c")

WIDTH, HEIGHT = 132, 152
STEP_MS = 40


CREATE_NO_WINDOW = 0x08000000


def driver(*args: str, timeout: int = 12) -> dict:
    """One cua-driver call, bounded, with no console window.

    Without CREATE_NO_WINDOW every poll spawns a conhost that flashes on the owner's
    desktop. A body that flickers a black rectangle twice a second is worse than no body.
    """
    try:
        done = subprocess.run([str(DRIVER), "call", *args], capture_output=True,
                              text=True, timeout=timeout,
                              creationflags=CREATE_NO_WINDOW)
        return json.loads(done.stdout or "{}")
    except (OSError, subprocess.SubprocessError, json.JSONDecodeError):
        return {}


def roster_row() -> dict:
    try:
        payload = json.loads(ROSTER.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    for row in payload.get("civilians", []):
        if row.get("id") == "lattice":
            return row
    return {}


def open_call() -> dict:
    try:
        payload = json.loads(CALLS.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    for row in payload.get("calls", []):
        if row.get("agent_id") == "lattice" and row.get("state") == "open":
            return row
    return {}


class LatticeCallBody(QWidget):
    def __init__(self) -> None:
        super().__init__(
            None,
            Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool
            | Qt.NoDropShadowWindowHint,
        )
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.setAttribute(Qt.WA_ShowWithoutActivating, True)
        self.resize(WIDTH, HEIGHT)

        screen = QApplication.primaryScreen().availableGeometry()
        self.floor = screen.bottom() - HEIGHT + 8
        self.left_edge = screen.left() + 24
        self.right_edge = screen.right() - WIDTH - 24
        self.move(self.right_edge, self.floor)

        self.phase = 0.0
        self.facing = -1
        self.mode = "walk"
        self.mode_left = 90
        self.said = ""
        self.said_left = 0
        self.row = roster_row()
        self.presence = presence_vector.show()
        self.vector = list(self.presence.get("state", {}).get("vector") or [])
        self.call = open_call()
        self.seen = {item.get("id") for item in self.call.get("queue", [])}
        self.cursor = None
        self.last_screen = ""
        VOICE_DIR.mkdir(parents=True, exist_ok=True)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.tick)
        self.timer.start(STEP_MS)
        self.watch = QTimer(self)
        self.watch.timeout.connect(self.refresh)
        self.watch.start(1000)
        self.eyes = QTimer(self)
        self.eyes.timeout.connect(self.look_at_cursor)
        self.eyes.start(250)

    # -- presence ----------------------------------------------------------
    def refresh(self) -> None:
        was = self.presence.get("visible")
        self.presence = presence_vector.show()
        self.vector = list(self.presence.get("state", {}).get("vector") or [])
        if was and not self.presence.get("visible"):
            self.say("not present: " + str(self.presence.get("reason")), 200)
        self.call = open_call()
        for item in self.call.get("queue", []):
            if item.get("id") in self.seen:
                continue
            self.seen.add(item.get("id"))
            text = str(item.get("text") or "").strip()
            if text:
                self.speak(text)

    def speak(self, text: str) -> None:
        """Say it on screen and in the body's own voice, and keep the receipt.

        `voice` exposes an engine, not a module-level synthesize; going through
        VoiceService keeps the profile table and the refusal rules in force.
        """
        self.say(text, 240)
        self.write_line(text)
        try:
            profile = {"id": "lattice", "engine": "spectrogram",
                       "label": self.row.get("name") or "Lattice",
                       "corpus_voice": self.row.get("corpus_voice") or "libritts_r-s675"}
            target = VOICE_DIR / f"reply-{datetime.datetime.now().strftime('%H%M%S')}.wav"
            receipt = voice.SpectrogramEngine(play=False).synthesize(profile, text, target)
            self.write_line(f"receipt {receipt.get('content_digest', '')[:24]}")
        except Exception as error:  # the voice path is allowed to refuse; the body stays
            self.write_line(f"voice refused: {type(error).__name__}: {error}")

    def write_line(self, text: str) -> None:
        try:
            with (VOICE_DIR / "transcript.jsonl").open("a", encoding="utf-8") as handle:
                handle.write(json.dumps({
                    "schema": "popit.call-transcript/1",
                    "at": datetime.datetime.now(datetime.timezone.utc)
                    .isoformat(timespec="seconds"),
                    "body": "lattice", "call": self.call.get("id", ""), "text": text,
                }, ensure_ascii=False) + "\n")
        except OSError:
            pass

    # -- sight -------------------------------------------------------------
    def look_at_cursor(self) -> None:
        state = driver("get_cursor_position")
        spot = state.get("position") or state
        if not isinstance(spot, dict):
            return
        x = spot.get("x")
        if isinstance(x, (int, float)):
            self.cursor = float(x)
            self.facing = 1 if self.cursor >= self.x() + WIDTH / 2 else -1

    def read_screen(self) -> str:
        state = driver("get_window_state", "--pid", str(int(self.cursor or 0)), timeout=8) \
            if False else {}
        tree = driver("get_accessibility_tree")
        names = [row.get("name") for row in tree.get("processes", [])[:12] if row.get("name")]
        self.last_screen = ", ".join(names)
        return self.last_screen

    # -- motion ------------------------------------------------------------
    def tick(self) -> None:
        self.mode_left -= 1
        if self.mode_left <= 0:
            self.mode = random.choice(["walk", "walk", "sit", "talk"])
            self.mode_left = (random.randint(60, 170) if self.mode == "walk"
                              else random.randint(45, 90))
            if self.mode == "talk" and self.presence.get("visible"):
                self.say(random.choice(["on the line", "I have the roster",
                                        "nothing dropped", "call is open"]),
                         self.mode_left)
        x, y = self.x(), self.y()
        if self.mode == "walk":
            self.phase += 0.9
            x += self.facing * 3
            if x <= self.left_edge:
                x, self.facing = self.left_edge, 1
            elif x >= self.right_edge:
                x, self.facing = self.right_edge, -1
            y = self.floor
        else:
            self.phase += 0.25
            y = self.floor + 4
        self.move(int(x), int(y))
        if self.said_left > 0:
            self.said_left -= 1
        self.update()

    def say(self, text: str, ticks: int = 110) -> None:
        self.said = text
        self.said_left = ticks
        self.mode = "talk"
        self.mode_left = ticks

    # -- surface -----------------------------------------------------------
    def paintEvent(self, _event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing, True)
        live = bool(self.presence.get("visible"))
        ink = BONE if live else QColor(120, 124, 130, 150)
        accent = GOLD if live else RED
        bob = math.sin(self.phase * 0.28) * 2.4
        cx, base = WIDTH / 2, 118 + bob

        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor(0, 0, 0, 90))
        painter.drawEllipse(QPointF(cx, base + 20), 30, 6)

        if self.vector:
            painter.setPen(QPen(accent, 1.4))
            for index, value in enumerate(self.vector[:8]):
                y = base - 46 + index * 5.0
                half = 8.0 + value * 15.0
                painter.drawLine(QPointF(cx - half, y), QPointF(cx + half, y))

        body = QPainterPath()
        body.addRoundedRect(QRectF(cx - 22, base - 44, 44, 44), 7, 7)
        painter.setBrush(GROUND)
        painter.setPen(QPen(ink, 1.6))
        painter.drawPath(body)
        painter.setBrush(QColor("#151a20") if live else QColor("#101216"))
        painter.setPen(QPen(DIM, 1.0))
        painter.drawRect(QRectF(cx - 13, base - 35, 26, 26))
        painter.setBrush(accent if self.mode == "talk" else DIM)
        painter.setPen(Qt.NoPen)
        painter.drawRect(QRectF(cx - 4, base - 26, 8, 8))

        painter.setBrush(GROUND)
        painter.setPen(QPen(ink, 1.6))
        painter.drawEllipse(QPointF(cx, base - 58), 17, 17)
        painter.setBrush(accent if self.mode == "talk" else ink)
        painter.setPen(Qt.NoPen)
        eye = self.facing * 2.0
        painter.drawEllipse(QPointF(cx - 5 + eye, base - 60), 2.6, 2.6)
        painter.drawEllipse(QPointF(cx + 5 + eye, base - 60), 2.6, 2.6)

        if self.mode == "walk":
            swing = math.sin(self.phase) * 7
            painter.setPen(QPen(ink, 2.2))
            painter.drawLine(QPointF(cx - 8, base), QPointF(cx - 8 + swing, base + 16))
            painter.drawLine(QPointF(cx + 8, base), QPointF(cx + 8 - swing, base + 16))
        else:
            painter.setPen(QPen(ink, 2.2))
            painter.drawLine(QPointF(cx - 8, base), QPointF(cx - 8, base + 14))
            painter.drawLine(QPointF(cx + 8, base), QPointF(cx + 8, base + 14))

        if self.said and self.said_left > 0:
            painter.setFont(self.font())
            metrics = painter.fontMetrics()
            text = metrics.elidedText(self.said, Qt.ElideRight, 230)
            box = metrics.boundingRect(text).adjusted(-8, -5, 8, 5)
            box.moveTopLeft(QPointF(2, max(0, base - 138)).toPoint())
            painter.setBrush(GROUND)
            painter.setPen(QPen(accent, 1.2))
            painter.drawRoundedRect(QRectF(box), 4, 4)
            painter.setPen(QPen(ink, 1))
            painter.drawText(box.adjusted(8, 5, -8, -5), Qt.AlignLeft | Qt.AlignVCenter, text)

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.LeftButton:
            live = bool(self.presence.get("visible"))
            self.say(("on the line " + str(self.row.get("number", ""))) if live
                     else str(self.presence.get("reason") or "not present"), 160)
        elif event.button() == Qt.RightButton:
            menu = QMenu(self)
            menu.addAction("Lattice - " + str(self.row.get("number", "")), lambda: None)
            menu.addAction("call: " + str(self.call.get("id") or "none"), lambda: None)
            menu.addAction("Read screen", lambda: self.say(self.read_screen(), 200))
            menu.addAction("Exit body", self.close)
            menu.exec(event.globalPosition().toPoint())


def main() -> int:
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(True)
    body = LatticeCallBody()
    body.show()
    if body.call:
        body.say("on the line, call open", 160)
    else:
        body.say("Lattice, systems orchestration", 160)
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
