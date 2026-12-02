"""Read the GTA 6 music and radio sections through the kit's carried path, not the harness.

The harness's `web_fetch` truncated this article at the same paragraph on every attempt and
`web_search` returned 401. The kit's carrier returned the full source in one ticketed act, so the
radio design's external facts are read here.

What the design actually needs from the game is narrow and behavioural, not a track list:

  * **how the radio is structured** — stations, and whether a station's identity is a genre, a DJ, or
    a location;
  * **what changes while you listen** — does the station react to the player's situation (wanted
    level, time of day, district), which is the "civilians on the radio channels" behaviour;
  * **what a civilian voice does on air** — talk segments, call-ins, DJ patter, adverts;
  * **how music is authored for it** — the licensed catalog plus original score distinction.

The sections are extracted by heading, and each fact is quoted with the heading it came from so a
reader can check it rather than trust a summary.

    python probes/gta6_radio_facts.py
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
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

PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()
SOURCE = "https://en.wikipedia.org/wiki/Grand_Theft_Auto_VI?action=raw"
# The headings worth reading for a radio renderer. Named, so a missing one is visible.
WANTED = ("Music", "Setting", "Gameplay", "Technology")


def fetch(debian: Debian, ticket: str, url: str) -> dict:
    command = (f"curl -sSL --max-time 60 -o /tmp/gta6.wiki "
               f"-w 'http:%{{http_code}} bytes:%{{size_download}}' {shlex.quote(url)}")
    run = debian.run(command, ticket=ticket)
    if run.get("state") != "executed":
        return {"state": "refused", "refusal": run.get("refusal"), "detail": run.get("stderr")}
    head = debian.run("wc -c /tmp/gta6.wiki", ticket=ticket)
    return {"state": "executed", "size": (head.get("stdout") or "").strip(),
            "stats": (run.get("stdout") or "").strip(),
            "driver_task": run.get("driver_task"), "tls": run.get("tls")}


def section(debian: Debian, ticket: str, heading: str) -> dict:
    """Pull one == Heading == section, up to the next same-level heading."""
    # awk keeps the section body; the regex on the heading line is anchored so `Music` does not
    # also match `Musical`.
    command = (f"awk '/^==+ *{heading} *==+$/{{f=1}} f && /^==[^=]/ && "
               f"!/^==+ *{heading} *==+$/ {{if(p)exit}} f{{print}} {{p=f}}' /tmp/gta6.wiki "
               f"| head -c 6000")
    run = debian.run(command, ticket=ticket)
    return {"heading": heading, "state": run.get("state"),
            "text": (run.get("stdout") or "").strip()}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--ticket", default="")
    parser.add_argument("--receipt", action="store_true")
    args = parser.parse_args(argv[1:])

    ledger = Ledger(OWN)
    debian = Debian(ledger)
    if not args.ticket:
        print("  a ticket is required; run probes/axis_ticket.py first and pass --ticket")
        return 2

    got = fetch(debian, args.ticket, SOURCE)
    print(f"  fetch: {got.get('state')} {got.get('size')} {got.get('stats')}")
    if got.get("state") != "executed":
        print(f"  refusal: {got.get('refusal')}")
        return 1

    sections = [section(debian, args.ticket, name) for name in WANTED]
    for entry in sections:
        print(f"\n  === {entry['heading']} === ({len(entry['text'])} chars)")

    # Extract the radio-relevant sentences. A sentence is kept only if it names radio, station, DJ,
    # music, soundtrack, or a civilian voice, so the report is evidence rather than a paste.
    keep = re.compile(r"radio|station|DJ|soundtrack|music|civilian|broadcast|playlist|song",
                      re.I)
    facts: list[dict] = []
    for entry in sections:
        for sentence in re.split(r"(?<=[.!?])\s+", entry["text"]):
            clean = re.sub(r"\[\[([^\]|]*\|)?([^\]]*)\]\]", r"\2", sentence)
            clean = re.sub(r"<ref[^>]*>.*?</ref>|<ref[^>]*/>", "", clean).strip()
            if not clean or not keep.search(clean):
                continue
            if len(clean) < 40:
                continue
            facts.append({"heading": entry["heading"], "text": clean[:600]})

    report = {"schema": "popit.gta6-radio-facts/1", "source": SOURCE, "fetch": got,
              "sections_read": [{"heading": e["heading"], "chars": len(e["text"])}
                                for e in sections],
              "facts": facts[:60], "fact_count": len(facts),
              "how_read": ("kit carrier: ticketed Debian.run -> curl -> the machine's /tmp, then awk "
                           "section extraction and sentence filter; not the harness's web_fetch")}
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"\n  radio-relevant sentences kept: {len(facts)}")
    for fact in facts[:18]:
        print(f"    [{fact['heading']}] {fact['text'][:190]}")
    print(f"\n  digest: {report['digest']}")

    if args.receipt:
        dispatch = Dispatch(OWN, ledger)
        dispatch.call("write_file", {"path": f"{BASE}/reports/gta6-radio-facts.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="gta6-radio-facts", facts=len(facts),
                      digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'gta6-radio-facts.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
