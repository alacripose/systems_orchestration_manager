"""Lattice's body: a Shimeji-style sprite driven by the family presence vector.

Presence is not a flag this process sets. It is read from
`tools/presence_vector.py`, which recomputes visibility from an admitted, dual-signed probe
and a 30 second ttl. When the probe stops answering, the vector expires and the body
withdraws: it fades, stops talking, and says what refused it.

So this body cannot lie about being present. It has no state of its own beyond where it is
standing.

    run     pythonw.exe probes/lattice_body.py
    probe   python probes/lattice_presence.py probe     (keeps presence live for 30s)

Right-click for the line and Exit.
"""
from __future__ import annotations

import datetime
import json
import math
import pathlib
import random
import sys

from PySide6.QtCore import QPointF, QRectF, QTimer, Qt
from PySide6.QtGui import QColor, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import QApplication, QMenu, QWidget

ROOT = pathlib.Path(r"F:/Documents/popit-shell")
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

import presence_vector  # noqa: E402

ROSTER = ROOT / "runlogs" / "toast" / "dialin.json"

GROUND = QColor("#0c0e11")
GOLD = QColor("#f0c454")
BONE = QColor("#e8e3d8")
DIM = QColor("#6b6f76")
RED = QColor("#b4463c")

WIDTH, HEIGHT = 132, 152
STEP_MS = 40


def roster_row() -> dict:
    try:
        payload = json.loads(ROSTER.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    for row in payload.get("civilians", []):
        if row.get("id") == "lattice":
            return row
    return {}


class LatticeBody(QWidget):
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
        self.talking_to = ""

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.tick)
        self.timer.start(STEP_MS)

        self.watch = QTimer(self)
        self.watch.timeout.connect(self.refresh_presence)
        self.watch.start(1000)

    # -- presence, read not asserted ---------------------------------------
    def refresh_presence(self) -> None:
        was = self.presence.get("visible")
        self.presence = presence_vector.show()
        now = self.presence.get("visible")
        self.vector = list(self.presence.get("state", {}).get("vector") or [])
        if was and not now:
            reason = str(self.presence.get("reason") or "withdrawn")
            self.say(f"not present: {reason}", 220)
        elif not was and now:
            self.say("Lattice, on the line.", 140)

    # -- motion ------------------------------------------------------------
    def tick(self) -> None:
        self.mode_left -= 1
        if self.mode_left <= 0:
            self.mode = random.choice(["walk", "walk", "walk", "sit", "talk"])
            self.mode_left = (random.randint(60, 170) if self.mode == "walk"
                              else random.randint(45, 90))
            if self.mode == "talk" and self.presence.get("visible"):
                self.say(random.choice([
                    "the desk is up",
                    "nothing dropped",
                    "I have the roster",
                    "counting receipts",
                    "55 civilians",
                ]), self.mode_left)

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

        # the vector body: eight coordinates from the probe digest, drawn as a spine
        if self.vector:
            painter.setPen(QPen(accent, 1.4))
            span = 30.0
            for index, value in enumerate(self.vector[:8]):
                y = base - 46 + index * 5.0
                half = 8.0 + (value * span * 0.5)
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
            text = metrics.elidedText(self.said, Qt.ElideRight, 210)
            box = metrics.boundingRect(text).adjusted(-8, -5, 8, 5)
            box.moveTopLeft(QPointF(4, max(0, base - 132)).toPoint())
            painter.setBrush(GROUND)
            painter.setPen(QPen(accent, 1.2))
            painter.drawRoundedRect(QRectF(box), 4, 4)
            painter.setPen(QPen(ink, 1))
            painter.drawText(box.adjusted(8, 5, -8, -5), Qt.AlignLeft | Qt.AlignVCenter, text)

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.LeftButton:
            live = bool(self.presence.get("visible"))
            state = ("on the line " + str(self.row.get("number", ""))) if live else \
                str(self.presence.get("reason") or "not present")
            self.say(state, 160)
        elif event.button() == Qt.RightButton:
            menu = QMenu(self)
            menu.addAction("Lattice - " + str(self.row.get("number", "")), lambda: None)
            menu.addAction("presence: " + str(self.presence.get("reason", "")), lambda: None)
            menu.addAction("Exit body", self.close)
            menu.exec(event.globalPosition().toPoint())


def main() -> int:
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(True)
    body = LatticeBody()
    body.show()
    body.say("Lattice, systems orchestration.", 140)
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
