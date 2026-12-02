"""Read the probe list in full, then ask each candidate what it gates.

The owner: *"the gater was already something implemented, it was a cua driver probe in the family that
I told buffy to make to ensure that it didn't do work outside of the devkit"*.

Two facts make the previous pass insufficient:

  * the code-based grep found only the three `AGENTS.md` headers, and a header that **names** a
    refusal is not a probe that **raises** it — so the gate either uses different words or lives in a
    probe whose text I have not read;
  * `civilian-restore/probes/` holds at least 26 probe files and my last list stopped at 80 lines of a
    `find` whose `-path` expression was malformed (`-o` bound the whole predicate, so the second
    `-maxdepth` never applied as intended).

So this lists every probe file across the family trees by name, and for each one prints the first
lines of its own docstring — because a gate probe describes itself, and reading 40 docstrings is
cheaper than guessing 40 filenames.

    python probes/list_probes_full.py --ticket <ticket> --receipt
"""
from __future__ import annotations

import argparse
import json
import pathlib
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

ROOTS = ("/srv/popit-shell /home/alacrity/civilian-restore /home/alacrity/cua-devkit "
         "/home/alacrity/popit-driver")
# No parentheses and no `-o`: the driver's shell rewrites this command before bash sees it, and the
# escaped `\(`/`\)` form came back as a failure with no output at all. Two plain `find` calls, one per
# extension, are duller and actually run.
LIST = f"find {ROOTS} -maxdepth 3 -path '*probes*' -name '*.py' 2>/dev/null | sort"
LIST_SH = f"find {ROOTS} -maxdepth 3 -path '*probes*' -name '*.sh' 2>/dev/null | sort"
# The docstring of every probe: the `head -4` of each file, flattened to one line, keyed by path.
HEADS = (f"for f in $(find {ROOTS} -maxdepth 3 -path '*probes*' -name '*.py' 2>/dev/null "
         f"| sort); do echo \"### $f\"; head -4 \"$f\" | tr '\\n' ' ' | cut -c1-200; echo; done")


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--ticket", default="")
    parser.add_argument("--receipt", action="store_true")
    args = parser.parse_args(argv[1:])

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    if not args.ticket:
        print("  a ticket is required for a Debian act; run probes/axis_ticket.py first")
        return 2

    ledger = Ledger(OWN)
    debian = Debian(ledger)
    listing = debian.run(LIST, ticket=args.ticket)
    shells = debian.run(LIST_SH, ticket=args.ticket)
    heads = debian.run(HEADS, ticket=args.ticket)

    files = [line.strip() for line in (listing.get("stdout") or "").splitlines() if line.strip()]
    files += [line.strip() for line in (shells.get("stdout") or "").splitlines() if line.strip()]

    # Group the docstring dump by its `### path` marker.
    docstrings: dict[str, str] = {}
    current = ""
    for line in (heads.get("stdout") or "").splitlines():
        if line.startswith("### "):
            current = line[4:].strip()
            docstrings[current] = ""
        elif current:
            docstrings[current] += " " + line.strip()

    # The gate is the probe whose own words are about working through the kit, or about refusing
    # work that does not. Scored rather than assumed, and every score is printed.
    keys = ("devkit", "dev-kit", "outside", "gate", "bypass", "collateral", "kit-only",
            "signed", "driver", "receipt")
    scored = []
    for path, text in docstrings.items():
        lowered = text.lower()
        score = sum(1 for key in keys if key in lowered)
        if score >= 2:
            scored.append({"path": path, "score": score, "head": text.strip()[:240]})
    scored.sort(key=lambda row: -row["score"])

    report = {"schema": "popit.probe-census/1",
              "probe_count": len(files), "probes": files,
              "docstrings_sampled": len(docstrings),
              "candidates": scored,
              "list_state": listing.get("state"), "heads_state": heads.get("state")}
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"  probes found: {len(files)}  (docstrings sampled: {len(docstrings)})")
    print(f"  list state={listing.get('state')}  heads state={heads.get('state')}")
    print(f"\n  candidates by devkit-gate wording ({len(scored)}):")
    for row in scored[:14]:
        print(f"    [{row['score']}] {row['path']}")
        print(f"        {row['head'][:190]}")
    print(f"\n  every probe path:")
    for path in files:
        print(f"    {path}")
    print(f"\n  digest: {report['digest']}")

    if args.receipt:
        dispatch = Dispatch(OWN, ledger)
        dispatch.call("write_file", {"path": f"{BASE}/reports/probe-census.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="probe-census", probes=len(files),
                      candidates=len(scored), digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'probe-census.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
