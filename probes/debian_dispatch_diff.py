"""What is actually different in the Debian kit's dispatch.py — is the gate in there?

`kit_three_way.py` measured that `dispatch.py`, `debian.py` and `toolcalls.py` differ between the
office's pinned copy and `/srv/popit-shell/tools/cua_devkit`. Three modules is a small enough surface
to read, and one of them is the file that would have to contain a gate asking for a dual signature
before a call enters a family project.

So this pulls the family copy's `dispatch.py` and looks for exactly that: a signature check, a
`signers` parameter on any handler, an admission call, or a refusal code about signing.

The office copy's `_write_file` is, verbatim:

    def _write_file(self, args: dict) -> dict:
        path = self._inside(args["path"])
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(args["content"], encoding="utf-8")
        return {"path": str(path), "bytes": len(args["content"].encode("utf-8"))}

No signature, no ticket, no gate. If the family copy is the same, then the dual-signature gate the
owner remembers was **not** in the devkit's write path, and any gate would live in the driver.

    python probes/debian_dispatch_diff.py --ticket <ticket> --receipt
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
DEBIAN_KIT = "/srv/popit-shell/tools/cua_devkit"
MODULES = ("dispatch.py", "debian.py", "toolcalls.py")

# The words that would mark a gate. Searched on the machine, so the answer is the family's file.
GATE_PATTERNS = ("signer", "dual", "signature", "gater", "gate(", "require_sign", "admit(")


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
    report: dict = {"schema": "popit.debian-dispatch-diff/1", "modules": {}}

    for name in MODULES:
        # The whole file: these are 7-15 KB and a partial read could miss the gate entirely.
        body = debian.run(f"cat {DEBIAN_KIT}/{name}", ticket=args.ticket)
        text = body.get("stdout") or ""
        office = (OWN / "devkit" / name).read_text(encoding="utf-8")
        # Cheap structural difference a reader can act on: line counts and the handler list.
        def handlers(source: str) -> list[str]:
            return sorted(line.split("def ")[1].split("(")[0].strip()
                          for line in source.splitlines() if line.strip().startswith("def _"))
        hits = {pattern: text.lower().count(pattern.lower()) for pattern in GATE_PATTERNS}
        report["modules"][name] = {
            "state": body.get("state"),
            "family_lines": text.count("\n") + 1 if text else 0,
            "office_lines": office.count("\n") + 1,
            "identical": text == office,
            "family_handlers": handlers(text),
            "office_handlers": handlers(office),
            "gate_word_counts_family": hits,
            "family_write_file": _slice(text, "def _write_file", "def _list_dir"),
            "office_write_file": _slice(office, "def _write_file", "def _list_dir"),
        }

    # The decisive question, stated plainly.
    dispatch = report["modules"]["dispatch.py"]
    family_write = dispatch["family_write_file"] or ""
    office_write = dispatch["office_write_file"] or ""
    gate_words = ("signer", "signature", "dual", "admit", "ticket", "gate")
    gates_write = any(word in family_write.lower() for word in gate_words)
    report["verdict"] = {
        "family_dispatch_gates_a_signature": gates_write,
        "write_file_body_identical": (family_write == office_write),
        "gate_words_in_family_write_file": [word for word in gate_words
                                            if word in family_write.lower()],
        "meaning": ("if the family's _write_file body is identical to the office's and carries no "
                    "signature check, then the devkit's write path never asked for a dual signature, "
                    "and the gate the owner remembers is either in the driver or was never built"),
    }
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    for name, row in report["modules"].items():
        print(f"\n  === {name}: identical={row['identical']} "
              f"(family {row['family_lines']} vs office {row['office_lines']} lines) ===")
        if row["family_handlers"] != row["office_handlers"]:
            only_family = sorted(set(row["family_handlers"]) - set(row["office_handlers"]))
            only_office = sorted(set(row["office_handlers"]) - set(row["family_handlers"]))
            print(f"    handlers only in family: {only_family}")
            print(f"    handlers only in office: {only_office}")
        print(f"    gate words in family copy: {row['gate_word_counts_family']}")
    print(f"\n  family _write_file gates on a signature: "
          f"{report['verdict']['family_dispatch_gates_a_signature']}")
    print(f"  write_file bodies identical: {report['verdict']['write_file_body_identical']}")
    print(f"\n  digest: {report['digest']}")

    if args.receipt:
        dispatch_obj = Dispatch(OWN, ledger)
        dispatch_obj.call("write_file", {"path": f"{BASE}/reports/debian-dispatch-diff.json",
                                         "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="debian-dispatch-diff",
                      gates_write=report["verdict"]["family_dispatch_gates_a_signature"],
                      digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'debian-dispatch-diff.json'}")
    return 0


def _slice(text: str, start: str, end: str) -> str:
    i = text.find(start)
    if i < 0:
        return ""
    j = text.find(end, i)
    return text[i:(j if j > 0 else i + 600)]


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
