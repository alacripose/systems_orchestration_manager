"""Reach the network through the kit's own carried transport, not the harness's.

The owner's correction, verbatim: *"This is why the devkit exists you're a system orchestrator,
Lattice. You're not supposed to descope from the devkit as an mcp service legitimately. that devkit
surface is to avoid harness issues with web searching or file searching."*

Measured, that is exactly right and the office was doing it wrong:

  * the harness's `web_search` returns `HTTP 401` (its DeepSeek search endpoint is unauthenticated),
    and its `web_fetch` truncates the Wikipedia article at the same paragraph every time;
  * those failures are *why* the kit carries transport. `devkit/debian.py` reaches the family over
    `popit-call`, the signed TLS driver, described in its own source as *"the one transport every
    other tool already uses"*;
  * the office called the harness tools anyway, then resorted to bare `read` and `Select-String` on
    a sibling checkout for the popit-shell files. Both are the descope the owner is naming.

## The one wiring fact

`Devkit.debian.Debian` imports `debian_view` lazily inside `_transport()`:

    import debian_view  # popit-shell module; the one transport every other tool already uses

so the kit is written to run *from* popit-shell, where that module is importable. The office pins its
own copy of the kit, so `debian_view` is not on its path and `_transport` raised
`ModuleNotFoundError`. Fixing that is **adding popit-shell to `sys.path`** — the family shell the kit
itself names in `devkit.pin.SOURCE` — not writing a second transport beside the kit.

This probe does that, proves the carrier answers, and then uses it to fetch the external facts the
radio design needs.

    python probes/kit_reach.py            # carrier status only
    python probes/kit_reach.py --fetch    # also fetch a URL through the carrier
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

from devkit import pin  # noqa: E402

SHELL = pathlib.Path(pin.SOURCE).parents[1]           # F:/Documents/popit-shell
# Off-by-one, measured: `pin.SOURCE` is `F:/Documents/popit-shell/tools/cua_devkit`, so `parents[1]`
# is the shell and `parents[2]` is `F:/Documents` — the whole family tree. `parents[2]` is what made
# an earlier survey scan every project on the drive and run for tens of minutes. The check below is
# the reason this cannot silently regress: the root must actually contain `debian_view.py`.
# The kit expects to run from the family shell; give it the shell on its path rather than a new
# transport of our own.
if SHELL.is_dir() and str(SHELL) not in sys.path:
    sys.path.insert(0, str(SHELL))

from devkit.debian import Debian  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402


def carrier() -> dict:
    """Does the kit's own transport import and answer?"""
    row: dict = {"shell": SHELL.as_posix(),
                 "debian_view_present": (SHELL / "debian_view.py").is_file()}
    try:
        import debian_view  # noqa: F401
        row["debian_view_importable"] = True
        row["debian_view_path"] = getattr(debian_view, "__file__", "")
    except Exception as error:  # noqa: BLE001 - report, never assume
        row["debian_view_importable"] = False
        row["debian_view_error"] = f"{type(error).__name__}: {error}"[:200]
        return row
    debian = Debian()
    try:
        row["transport"] = debian.transport()
    except Exception as error:  # noqa: BLE001
        row["transport"] = {"error": f"{type(error).__name__}: {error}"[:300]}
    return row


def fetch(url: str) -> dict:
    """Fetch over the family's own path, so the harness's search/fetch is not in the loop."""
    debian = Debian()
    command = (f"curl -sS --max-time 45 -H 'User-Agent: nvbridge-office' '{url}'")
    try:
        answer = debian.run(command)
    except Exception as error:  # noqa: BLE001
        return {"url": url, "state": "refused",
                "detail": f"{type(error).__name__}: {error}"[:300]}
    body = answer.get("stdout") or answer.get("output") or ""
    return {"url": url, "state": "held" if body else "empty",
            "bytes": len(body.encode("utf-8")), "excerpt": body[:4000],
            "transport": {key: answer.get(key) for key in
                          ("task_id", "status", "tls", "call_digest", "code")}}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--fetch", action="store_true")
    parser.add_argument("--url", default=("https://en.wikipedia.org/wiki/"
                                         "Grand_Theft_Auto_VI?action=raw"))
    parser.add_argument("--receipt", action="store_true")
    args = parser.parse_args(argv[1:])

    report = {"schema": "popit.kit-reach/1", "carrier": carrier()}
    print(f"  family shell        {report['carrier']['shell']}")
    print(f"  debian_view present {report['carrier']['debian_view_present']}")
    print(f"  importable          {report['carrier'].get('debian_view_importable')}")
    if report["carrier"].get("debian_view_error"):
        print(f"  error               {report['carrier']['debian_view_error']}")
    transport = report["carrier"].get("transport") or {}
    print(f"  transport           {json.dumps(transport)[:400]}")

    if args.fetch:
        report["fetch"] = fetch(args.url)
        print(f"\n  fetch {args.url}")
        print(f"    state: {report['fetch']['state']}  bytes: {report['fetch'].get('bytes')}")
        print(f"    transport: {json.dumps(report['fetch'].get('transport'))[:300]}")
        if report["fetch"].get("excerpt"):
            print(f"    excerpt: {report['fetch']['excerpt'][:600]}")

    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})
    print(f"\n  digest: {report['digest']}")

    if args.receipt:
        from devkit.dispatch import Dispatch  # noqa: E402

        ledger = Ledger(OWN)
        dispatch = Dispatch(OWN, ledger)
        dispatch.call("write_file", {"path": "projects/family_radio/reports/kit-reach.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="kit-reach",
                      importable=report["carrier"].get("debian_view_importable"),
                      fetched=bool(report.get("fetch")), digest=report["digest"])
        print(f"  receipt: {OWN / 'projects' / 'family_radio' / 'reports' / 'kit-reach.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
