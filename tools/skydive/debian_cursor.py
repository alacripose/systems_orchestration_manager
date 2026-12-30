#!/usr/bin/env python3
"""Skydive Debian cursor helper. Marlowe and Oriel own the Debian box.
Draws relay/hosts/debian/*.json cursors on the X11 display and gives a CLI.
Python 3 standard library only. Start it only with the owners' word."""
import argparse, ctypes, ctypes.util, json, os, re, signal, subprocess, sys, time
SAFE = re.compile(r"^[A-Za-z0-9._-]{1,64}$")
RELAY_DEB = "/mnt/f/Documents/systems_orchestration_manager/runlogs/skydive-relay"
RELAY_WIN = "F:/Documents/systems_orchestration_manager/runlogs/skydive-relay"
P, U, I, C, S, V = ctypes.c_void_p, ctypes.c_ulong, ctypes.c_int, ctypes.c_char_p, ctypes.c_short, ctypes.c_uint

def relay_default():
    return RELAY_DEB if os.path.isdir("/mnt/f/Documents/systems_orchestration_manager") else RELAY_WIN

def iso_now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())

def write_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp-" + str(os.getpid())
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2); fh.write("\n")
    os.replace(tmp, path)

def roster():
    for p in ("/mnt/f/Documents/systems_orchestration_manager/orchestration-devkit/roster.json",
              "F:/Documents/systems_orchestration_manager/orchestration-devkit/roster.json"):
        if not os.path.isfile(p): continue
        try: d = json.load(open(p, "r", encoding="utf-8"))
        except Exception: continue
        names = {str(r["name"]).strip().lower() for r in d.get("members", []) if isinstance(r, dict) and r.get("name")}
        if names: return names
    return set()

class XColor(ctypes.Structure):
    _fields_ = [("pixel", U), ("red", ctypes.c_ushort), ("green", ctypes.c_ushort), ("blue", ctypes.c_ushort), ("flags", ctypes.c_char), ("pad", ctypes.c_char)]
class XPoint(ctypes.Structure):
    _fields_ = [("x", S), ("y", S)]
class XAttrs(ctypes.Structure):
    _fields_ = [("background_pixmap", U), ("background_pixel", U), ("border_pixmap", U), ("border_pixel", U),
                ("bit_gravity", I), ("win_gravity", I), ("backing_store", I), ("backing_planes", U),
                ("backing_pixel", U), ("save_under", I), ("event_mask", ctypes.c_long), ("do_not_propagate_mask", ctypes.c_long),
                ("override_redirect", I), ("colormap", U), ("cursor", U)]
ERRH = ctypes.CFUNCTYPE(I, P, P)

class X11:
    def __init__(self, name):
        self.x = ctypes.CDLL(ctypes.util.find_library("X11") or "libX11.so.6")
        self.e = ctypes.CDLL(ctypes.util.find_library("Xext") or "libXext.so.6")
        self.d = self.x.XOpenDisplay(str(name).encode())
        if not self.d: raise RuntimeError("cannot open display %s" % name)
        self._bind()
        self.handler = ERRH(lambda _d, _e: 0)
        self.x.XSetErrorHandler(self.handler)
        self.screen = self.x.XDefaultScreen(self.d); self.root = self.x.XDefaultRootWindow(self.d)
        self.depth = self.x.XDefaultDepth(self.d, self.screen)
        self.cmap = self.x.XDefaultColormap(self.d, self.screen)
        self.w = self.x.XDisplayWidth(self.d, self.screen); self.h = self.x.XDisplayHeight(self.d, self.screen)
        self.font = self.x.XLoadFont(self.d, b"fixed") or self.x.XLoadFont(self.d, b"9x15")
        self.orange, self.white = self.pixel(255, 140, 0), self.pixel(255, 255, 255)
        self.dark, self.light = self.pixel(18, 20, 26), self.pixel(255, 212, 241)

    def _bind(self):
        x, e = self.x, self.e
        for n, r, a in [("XOpenDisplay", P, [C]), ("XDefaultScreen", I, [P]), ("XDefaultRootWindow", U, [P]),
            ("XDefaultDepth", I, [P, I]), ("XDefaultColormap", U, [P, I]), ("XDisplayWidth", I, [P, I]),
            ("XDisplayHeight", I, [P, I]), ("XLoadFont", U, [P, C]), ("XAllocColor", I, [P, U, ctypes.POINTER(XColor)])]:
            f = getattr(x, n); f.restype, f.argtypes = r, a
        f = x.XCreateWindow; f.restype = U
        f.argtypes = [P, U, I, I, V, V, V, I, V, P, U, ctypes.POINTER(XAttrs)]
        x.XCreatePixmap.restype = U; x.XCreatePixmap.argtypes = [P, U, V, V, V]
        x.XFreePixmap.argtypes = [P, U]
        x.XCreateGC.restype = P; x.XCreateGC.argtypes = [P, U, U, P]
        x.XFreeGC.argtypes = [P, P]; x.XSetForeground.argtypes = [P, P, U]; x.XSetFont.argtypes = [P, P, U]
        x.XFillRectangle.argtypes = [P, U, P, I, I, V, V]
        x.XFillPolygon.argtypes = [P, U, P, ctypes.POINTER(XPoint), I, I, I]
        x.XDrawLines.argtypes = [P, U, P, ctypes.POINTER(XPoint), I, I]
        x.XDrawString.argtypes = [P, U, P, I, I, C, I]
        x.XStoreName.argtypes = [P, U, C]; x.XMapRaised.argtypes = [P, U]; x.XDestroyWindow.argtypes = [P, U]
        x.XFlush.argtypes = [P]; x.XCloseDisplay.argtypes = [P]
        x.XSetErrorHandler.argtypes = [ERRH]; x.XSetErrorHandler.restype = P
        e.XShapeCombineMask.argtypes = [P, U, I, I, I, U, I]; e.XShapeCombineMask.restype = None

    def pixel(self, r, g, b):
        c = XColor(); c.red, c.green, c.blue, c.flags = r * 257, g * 257, b * 257, 7
        return c.pixel if self.x.XAllocColor(self.d, self.cmap, ctypes.byref(c)) else 0

    def close(self):
        try: self.x.XCloseDisplay(self.d)
        except Exception: pass

    def cursor_window(self, x, y, name):
        w, h = max(120, len(name) * 7 + 18), 64
        wx, wy = max(0, min(self.w - w, int(x) - 4)), max(0, min(self.h - h, int(y) - 4))
        a = XAttrs(); a.override_redirect, a.background_pixel, a.border_pixel = 1, self.orange, self.white
        win = self.x.XCreateWindow(self.d, self.root, wx, wy, w, h, 0, self.depth, 1, None, 0x020A, ctypes.byref(a))
        if not win: return None
        pts = [XPoint(4, 4), XPoint(4, 30), XPoint(10, 23), XPoint(16, 36), XPoint(21, 34), XPoint(15, 21), XPoint(24, 21)]
        arr = (XPoint * len(pts))(*pts)
        lx, ly, lh, lw = 4, 38, 20, min(w - 8, len(name) * 7 + 12)
        mask = self.x.XCreatePixmap(self.d, self.root, w, h, 1)
        mgc = self.x.XCreateGC(self.d, mask, 0, None)
        self.x.XSetForeground(self.d, mgc, 1)
        self.x.XFillPolygon(self.d, mask, mgc, arr, len(pts), 0, 0)
        self.x.XFillRectangle(self.d, mask, mgc, lx, ly, lw, lh)
        self.e.XShapeCombineMask(self.d, win, 0, 0, 0, mask, 0)
        self.x.XFreeGC(self.d, mgc); self.x.XFreePixmap(self.d, mask)
        gc = self.x.XCreateGC(self.d, win, 0, None)
        self.x.XSetFont(self.d, gc, self.font)
        self.x.XSetForeground(self.d, gc, self.orange); self.x.XFillPolygon(self.d, win, gc, arr, len(pts), 0, 0)
        self.x.XSetForeground(self.d, gc, self.white); self.x.XDrawLines(self.d, win, gc, arr, len(pts), 0)
        self.x.XSetForeground(self.d, gc, self.dark); self.x.XFillRectangle(self.d, win, gc, lx, ly, lw, lh)
        self.x.XSetForeground(self.d, gc, self.light)
        raw = name.encode("utf-8")[:64]
        self.x.XDrawString(self.d, win, gc, lx + 5, ly + 15, raw, len(raw))
        self.x.XFreeGC(self.d, gc)
        self.x.XStoreName(self.d, win, ("Skydive " + name).encode())
        self.x.XMapRaised(self.d, win); self.x.XFlush(self.d)
        return win
def daemon(relay, disp):
    hosts = os.path.join(relay, "hosts", "debian"); os.makedirs(hosts, exist_ok=True)
    pidf = os.path.join(relay, "debian-daemon.pid")
    if os.path.isfile(pidf):
        try:
            old = int(open(pidf).read().strip())
            if old > 0:
                os.kill(old, 0); print(json.dumps({"held": False, "refusal": "daemon-already-running", "pid": old})); return 1
        except Exception: pass
    open(pidf, "w").write(str(os.getpid()))
    keep = [True]
    signal.signal(signal.SIGTERM, lambda *_: keep.__setitem__(0, False))
    signal.signal(signal.SIGINT, lambda *_: keep.__setitem__(0, False))
    x = X11(disp); wins = {}; seen = {}
    try:
        while keep[0]:
            active = set()
            try: names = sorted(os.listdir(hosts))
            except OSError: names = []
            for fn in names:
                if not fn.endswith(".json"): continue
                try: st = json.load(open(os.path.join(hosts, fn), "r", encoding="utf-8"))
                except Exception: continue
                ag = str(st.get("agent") or fn[:-5])
                if not SAFE.match(ag): continue
                if st.get("released"):
                    if ag in wins: x.x.XDestroyWindow(x.d, wins.pop(ag)); seen.pop(ag, None)
                    continue
                px, py = st.get("x"), st.get("y")
                if not isinstance(px, (int, float)) or not isinstance(py, (int, float)): continue
                sc = st.get("screen") or {}; sw = float(sc.get("width") or x.w); sh = float(sc.get("height") or x.h)
                ax, ay = int(round(px * x.w / sw)), int(round(py * x.h / sh))
                active.add(ag); sig = (ax, ay, ag, st.get("seq"), st.get("updated_at"))
                if seen.get(ag) == sig and ag in wins: continue
                if ag in wins: x.x.XDestroyWindow(x.d, wins.pop(ag))
                win = x.cursor_window(ax, ay, ag)
                if win: wins[ag] = win; seen[ag] = sig
            for ag in list(wins):
                if ag not in active: x.x.XDestroyWindow(x.d, wins.pop(ag)); seen.pop(ag, None)
            x.x.XFlush(x.d); time.sleep(0.15)
    finally:
        for w in list(wins.values()):
            try: x.x.XDestroyWindow(x.d, w)
            except Exception: pass
        x.close()
        try:
            if open(pidf).read().strip() == str(os.getpid()): os.remove(pidf)
        except Exception: pass
    return 0

def ensure(relay, disp):
    os.makedirs(relay, exist_ok=True)
    pidf = os.path.join(relay, "debian-daemon.pid")
    if os.path.isfile(pidf):
        try:
            old = int(open(pidf).read().strip())
            if old > 0:
                os.kill(old, 0); return {"held": True, "state": "daemon-already-running", "pid": old}
        except Exception: pass
    log = open(os.path.join(relay, "debian-daemon.log"), "ab")
    subprocess.Popen([sys.executable, os.path.abspath(__file__), "--daemon", "--relay-dir", relay, "--display", disp],
                     stdin=subprocess.DEVNULL, stdout=log, stderr=log, start_new_session=True, close_fds=True)
    for _ in range(40):
        time.sleep(0.05)
        if os.path.isfile(pidf):
            try:
                pid = int(open(pidf).read().strip())
                if pid > 0: return {"held": True, "state": "daemon-started", "pid": pid, "log": os.path.join(relay, "debian-daemon.log")}
            except Exception: pass
    return {"held": False, "refusal": "daemon-not-started", "log": os.path.join(relay, "debian-daemon.log")}

def cli(a, relay):
    ag = str(a.agent or "").strip()
    if not SAFE.match(ag): return {"held": False, "refusal": "agent-name-invalid"}
    host = str(a.host or "debian").lower()
    if host not in ("windows", "debian"): return {"held": False, "refusal": "host-not-known"}
    names = roster()
    if names and ag.lower() not in names: return {"held": False, "refusal": "unknown-civilian", "agent": ag}
    if a.action != "release" and (a.x is None or a.y is None): return {"held": False, "refusal": "cursor-point-required"}
    now = iso_now()
    if host == "debian":
        path = os.path.join(relay, "hosts", "debian", ag + ".json")
        if a.action == "release":
            st = {"schema": "openlock.skydive-relay-cursor/1", "host": "debian", "agent": ag, "released": True, "reason": "debian-cli-release", "updated_at": now, "seq": time.time_ns()}
        else:
            st = {"schema": "openlock.skydive-relay-cursor/1", "host": "debian", "agent": ag, "origin": "debian-cli", "x": int(a.x), "y": int(a.y), "screen": {"width": a.screen_width, "height": a.screen_height}, "bubble": None, "connected_at": now, "updated_at": now, "seq": time.time_ns(), "released": False}
        write_json(path, st)
        return {"held": True, "tool": "debian_cursor", "host": "debian", "agent": ag, "action": a.action, "x": a.x, "y": a.y, "relay_file": path, "at": now}
    path = os.path.join(relay, "requests", ag + ".json")
    req = {"agent": ag, "action": "cursor_release" if a.action == "release" else "cursor_move", "host": "windows", "x": a.x, "y": a.y, "at": now, "id": "%s-%s" % (ag, time.time_ns())}
    write_json(path, req)
    return {"held": True, "tool": "debian_cursor", "host": "windows", "agent": ag, "action": req["action"], "x": a.x, "y": a.y, "request_file": path, "at": now}

def main():
    p = argparse.ArgumentParser(description="Skydive Debian cursor helper")
    p.add_argument("--relay-dir", default=None); p.add_argument("--display", default=os.environ.get("DISPLAY") or ":99")
    p.add_argument("--daemon", action="store_true"); p.add_argument("--ensure", action="store_true")
    p.add_argument("--agent"); p.add_argument("--host", default="debian")
    p.add_argument("--action", default="cursor_move", choices=["cursor_start", "cursor_move", "cursor_travel", "release"])
    p.add_argument("--x", type=int); p.add_argument("--y", type=int)
    p.add_argument("--screen-width", type=int, default=1920); p.add_argument("--screen-height", type=int, default=1080)
    a = p.parse_args(); relay = a.relay_dir or relay_default()
    if a.daemon: return daemon(relay, a.display)
    if a.ensure:
        print(json.dumps(ensure(relay, a.display), sort_keys=True)); return 0
    if not a.agent: p.error("give --agent, or --daemon or --ensure")
    r = cli(a, relay); print(json.dumps(r, sort_keys=True)); return 0 if r.get("held") else 1

if __name__ == "__main__":
    sys.exit(main())
