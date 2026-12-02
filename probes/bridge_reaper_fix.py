"""Release a call whose external harness died without leaving.

`toast.py:bridge_join` records an external session in `self.bridges` with a `seen` timestamp, and
`calls.mark_external` sets a call-level `external` flag. While that flag is set, `ask_mind` stands
down so the harness owns turn-taking — which is right when the harness is alive.

Nothing expires a session. `self.bridges` is cleared only by `bridge_leave`, so a harness that
crashes, is killed, or loses its process leaves its session in memory forever and the call stays
`external: true` with nobody behind it. Measured this session:

  * `probes/commons_resident.py` died at 17:10:33 on an argument-quoting mistake;
  * it never reached its `finally`, so it never called `call.leave`;
  * `call-1796164517-81` still reported `external: true` at 17:14, four minutes later;
  * the desk therefore would not answer as Buffy and no harness answered either.

The owner heard the result as a second speaker on Buffy's line. So the fix is a reaper: a session
that has not been polled or spoken through for longer than a grace period is released the same way
a deliberate leave releases it, and the release is archived so it is visible rather than silent.

    python probes/bridge_reaper_fix.py --dry-run
    python probes/bridge_reaper_fix.py
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

ROOT = pathlib.Path(r"F:/Documents/popit-shell")
TOAST = ROOT / "toast.py"
OWN = pathlib.Path(__file__).resolve().parent

REAPER = '''
    BRIDGE_GRACE_SECONDS = 150.0

    def reap_bridges(self) -> list[dict]:
        """Release external sessions that have gone quiet.

        A harness that dies never calls `call.leave`, so its session would otherwise hold the
        call's `external` flag for the life of this process and the desk would stand down while
        nobody answered. The owner heard that as a second speaker on the line, which is worse than
        silence because it is attributed to the wrong agent.

        Silence is the only signal available: a live harness polls `call.turns` and speaks through
        `call.say`, and both refresh `seen`. So a session quiet for longer than the grace period
        is treated as gone and released the way `bridge_leave` releases it.

        The grace is generous on purpose. A harness thinking for two minutes is normal, and
        evicting a working agent mid-turn would be a worse fault than the one this fixes.
        """
        released = []
        now = time.monotonic()
        with self.bridge_lock:
            quiet = []
            for session, state in list(self.bridges.items()):
                seen_iso = str(state.get("seen") or "")
                seen_at = state.get("seen_monotonic")
                if seen_at is None:
                    # First sight of an older session: stamp it rather than evict it, so an
                    # upgrade cannot drop a harness that is mid-turn.
                    state["seen_monotonic"] = now
                    quiet.append((session, 0.0))
                    continue
                quiet.append((session, now - float(seen_at)))
            expired = [(session, idle) for session, idle in quiet
                       if idle > self.BRIDGE_GRACE_SECONDS]
        for session, idle in expired:
            with self.bridge_lock:
                state = self.bridges.get(session)
            if state is None:
                continue
            try:
                self.calls.mark_external(state["call"], False)
            except Exception:  # noqa: BLE001 - a call already closed is not a failure here
                pass
            with self.bridge_lock:
                self.bridges.pop(session, None)
            self.archive.add(
                "event",
                f"external agent harness expired after {idle:.0f}s quiet \\u00b7 "
                f"{state['agent']} \\u00b7 {state['call']}",
                role=state["agent"], call=state["call"], external=False)
            released.append({"session": session, "call": state["call"],
                             "agent": state["agent"], "idle_seconds": round(idle, 1)})
        return released
'''

TOUCH = '''        with self.bridge_lock:
            if session in self.bridges:
                self.bridges[session]["seen"] = iso()
                self.bridges[session]["seen_monotonic"] = time.monotonic()
'''

OLD_TOUCH = '''        with self.bridge_lock:
            if session in self.bridges:
                self.bridges[session]["seen"] = iso()
'''

JOIN_ANCHOR = '''    def bridge_leave(self, session: str) -> dict:'''

TURN_OLD = '''                "cursor": max(0, latest - 12), "joined": iso(), "seen": iso(),'''

TURN_NEW = '''                "cursor": max(0, latest - 12), "joined": iso(), "seen": iso(),
                "seen_monotonic": time.monotonic(),'''


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv[1:])

    text = TOAST.read_text(encoding="utf-8")
    applied = []

    if "def reap_bridges" not in text:
        if JOIN_ANCHOR not in text:
            raise SystemExit("anchor bridge_leave not found; refusing to guess")
        text = text.replace(JOIN_ANCHOR, REAPER.strip("\n") + "\n\n" + JOIN_ANCHOR, 1)
        applied.append("added reap_bridges")

    if OLD_TOUCH in text and "seen_monotonic" not in text.split(OLD_TOUCH)[1][:200]:
        text = text.replace(OLD_TOUCH, TOUCH, 1)
        applied.append("stamped seen_monotonic on say")

    if TURN_OLD in text:
        text = text.replace(TURN_OLD, TURN_NEW, 1)
        applied.append("stamped seen_monotonic on join")

    # Reap lazily at the two moments a stale flag actually matters, rather than starting a timer
    # thread: a flag can only hurt when the desk decides whether to stand down, or when a new
    # harness joins. Reaping there means no background loop to forget to start and nothing to
    # stop on shutdown.
    if "self.reap_bridges()" not in text:
        # 1. before the stand-down decision in ask_mind
        ask_anchor = '''        actives = self.calls.actives()
        by_name = {call["agent"]: call for call in actives}'''
        ask_new = '''        # A dead harness leaves the call marked external, so release any silent session before
        # deciding whether to stand down. Without this the desk stays silent for the life of the
        # process because a client that crashed never said goodbye.
        self.reap_bridges()
        actives = self.calls.actives()
        by_name = {call["agent"]: call for call in actives}'''
        if ask_anchor in text:
            text = text.replace(ask_anchor, ask_new, 1)
            applied.append("reap before ask_mind stand-down")
        else:
            applied.append("NOTE: ask_mind anchor not found")

        # 2. before a new harness attaches
        join_anchor = '''        name = " ".join(str((admission or {}).get("agent") or agent or "Buffy").split()) or "Buffy"'''
        if join_anchor in text:
            text = text.replace(
                join_anchor,
                '''        self.reap_bridges()
''' + join_anchor, 1)
            applied.append("reap before bridge_join")
        else:
            applied.append("NOTE: bridge_join anchor not found")

    print(json.dumps({"applied": applied, "dry_run": args.dry_run}, indent=2))
    if args.dry_run or not applied:
        return 0
    TOAST.write_text(text, encoding="utf-8")
    print(f"  wrote {TOAST}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
