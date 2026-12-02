"""Get an Axis ticket through the family's own route, then use the kit's carrier with it.

The office hit `debian-act-not-ticketed`, which is the kit working correctly: every Debian act needs
an Axis ticket, and the ticket is issued by the machine's Axis over the family sequence
(`tools/kit_axis_act.py`):

    register the driver -> attest it -> POST /api/axis/tickets -> carry the act -> present the receipt

This does the ticket step only, using the same `axis_post` shape the family script uses, and then
uses the resulting ticket with `Debian.run` to fetch the external facts the radio design needs. That
keeps the network read on the kit's carried path with a ticket behind it, instead of the harness's
`web_search` (401) and `web_fetch` (truncating).

    python probes/axis_ticket.py --probe      # just ask the Axis, write the receipt
    python probes/axis_ticket.py --fetch URL  # ask, then fetch through the carrier
"""
from __future__ import annotations

import argparse
import datetime
import json
import pathlib
import shlex
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

from devkit import pin  # noqa: E402

SHELL = pathlib.Path(pin.SOURCE).parents[1]
if SHELL.is_dir() and str(SHELL) not in sys.path:
    sys.path.insert(0, str(SHELL))

from devkit.debian import Debian  # noqa: E402
from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

AXIS = "http://127.0.0.1:8787"
DRIVER = "desktop-cua-node"
# Mirrors the capabilities the family's own script declares; a ticket is issued for a declared action.
CAPABILITIES = ["tools.list", "test.run", "command.run", "file.read", "fs.read", "suite.run"]
PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()


def kit_digest() -> str:
    """The kit's own autology digest, which the family script uses as its attestation verifier."""
    pinned = json.loads((OWN / "devkit" / "PINNED.json").read_text(encoding="utf-8"))
    return str(pinned.get("kit_digest") or "")[:32]


def axis_post(debian: Debian, path: str, body: dict) -> dict:
    command = (f"curl -s -m 8 -X POST {AXIS}{path} -H 'content-type: application/json' "
               f"-d {shlex.quote(json.dumps(body))}")
    row = debian._exec(command)
    text = (row.get("stdout") or "").strip()
    try:
        return json.loads(text) if text else {"refused": "axis-empty",
                                              "detail": (row.get("stderr") or "")[-200:]}
    except ValueError:
        return {"refused": "axis-body", "detail": text[:300]}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--probe", action="store_true")
    parser.add_argument("--fetch", default="")
    parser.add_argument("--receipt", action="store_true")
    args = parser.parse_args(argv[1:])

    ledger = Ledger(OWN)
    debian = Debian(ledger)
    steps: dict = {}

    # 1. Register the driver. The Axis wants `id` (a package-shaped name) and `kind`, not `driver`.
    steps["register"] = axis_post(debian, "/api/axis/drivers",
                                  {"id": DRIVER, "kind": "cua-node",
                                   "revision": "2026.12.02", "capabilities": CAPABILITIES})
    # 2. Attest it. `expiresAt` is epoch MILLISECONDS in the family script, not seconds — the first
    #    attempt sent a seconds value, which the Axis read as a past date and refused with
    #    `attestation-expired: expiry is not in the future`. That refusal was correct.
    expires = int(datetime.datetime.now(datetime.timezone.utc).timestamp() * 1000) + 3_600_000
    steps["attest"] = axis_post(debian, "/api/axis/attest",
                                {"driver": DRIVER, "verifier": f"office {kit_digest()}",
                                 "expiresAt": expires})
    # 3. Ask for a ticket for one declared action.
    steps["ticket"] = axis_post(debian, "/api/axis/tickets",
                                {"driver": DRIVER, "action": "command.run", "scope": "device"})
    ticket = (steps["ticket"].get("ticket") or {}) if isinstance(steps["ticket"], dict) else {}
    ticket_id = ticket.get("id") if isinstance(ticket, dict) else None

    print(f"  register: {json.dumps(steps['register'])[:220]}")
    print(f"  attest:   {json.dumps(steps['attest'])[:220]}")
    print(f"  ticket:   id={ticket_id}  {json.dumps(steps['ticket'])[:220]}")

    fetched = {}
    if args.fetch and ticket_id:
        # 4. Carry the read with the ticket. Save to a file first: a large body over the driver's
        # stdout would be truncated by the carrier's own output limit.
        command = (f"curl -sSL --max-time 60 -o /tmp/office-fetch.txt -w 'http:%{{http_code}} "
                   f"bytes:%{{size_download}}' {shlex.quote(args.fetch)}")
        run = debian.run(command, ticket=str(ticket_id))
        fetched = {"command_state": run.get("state"), "refusal": run.get("refusal"),
                   "stdout": (run.get("stdout") or "")[:200],
                   "driver_task": run.get("driver_task"), "tls": run.get("tls"),
                   "call_digest": run.get("call_digest")}
        if run.get("state") == "executed":
            head = debian.run("head -c 3500 /tmp/office-fetch.txt", ticket=str(ticket_id))
            fetched["excerpt"] = (head.get("stdout") or "")[:3500]
            fetched["head_state"] = head.get("state")
        print(f"\n  fetch {args.fetch}")
        print(f"    state={fetched['command_state']}  {fetched.get('stdout')}")
        if fetched.get("excerpt"):
            print(f"    excerpt: {fetched['excerpt'][:900]}")

    report = {"schema": "popit.axis-ticket/1", "axis": AXIS, "driver": DRIVER,
              "capabilities": CAPABILITIES, "steps": steps, "ticket_id": ticket_id,
              "fetch": fetched}
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})
    print(f"\n  digest: {report['digest']}")

    if args.receipt:
        dispatch = Dispatch(OWN, ledger)
        dispatch.call("write_file", {"path": f"{BASE}/reports/axis-ticket.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="axis-ticket", ticket=ticket_id,
                      fetched=bool(fetched.get("excerpt")), digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'axis-ticket.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
