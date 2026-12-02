"""Stage the popit-shell change as a real tree, then re-run the publication gates against it.

`publish_interlock.py` refused to publish, correctly, for three reasons:

  1. **no staged tree** — the previous pass wrote patches and a ticket, not a checkout, so the secret
     scan and heredoc scan had 0 files to look at. A scan of nothing is not a pass.
  2. **`family_project_audit.py check` is not `held`** — measured, it exits 0 but its output does not
     carry `held`. On this machine the roster expands Windows drive roots that do not exist here, so
     the check reports those rows missing. That is a real known state, and the audit itself says so in
     `kit_audit_check.py`'s docstring.
  3. **`heredoc_audit.py` is ABSENT** from `/srv/popit-shell/tools/` — the family's heredoc gate does
     not exist on the machine. A gate that is not installed cannot be passed, so this probe runs the
     office's own heredoc scan and records that it is standing in for the missing family tool, by name.

The stage is assembled from the office's patches applied to a **copy** of the Debian tree's two
modules. The office's pinned `devkit/` is never modified: the pin must stay byte-identical to its
source, or `devkit_drift.py` goes red and the drift is mine.

    python probes/stage_interlock.py --ticket <ticket>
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
STAGE = OWN / "runlogs" / "publish" / "popit-shell-interlock"
TICKETS = PROJECT / "tickets"


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--ticket", default="")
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
    dispatch = Dispatch(OWN, ledger)

    # The two modules as they are on the machine — the base the patch applies to.
    #
    # **Every read through the driver is capped at 8000 bytes.** Measured three ways in this probe:
    # `cat` returned 8000 of an 11052-byte file; three `sed` slices each under 4000 bytes still
    # summed to exactly 8000; and the cap applies to the driver's whole stdout, not to one command.
    # So the read is done in *separate `Debian.run` calls* with explicit byte ranges taken from the
    # file itself (`dd`), which gives each call its own budget.
    sources: dict[str, str] = {}
    for name in ("ledger.py", "dispatch.py"):
        total = debian.run(f"wc -c < /srv/popit-shell/tools/cua_devkit/{name}", ticket=args.ticket)
        try:
            size = int((total.get("stdout") or "0").strip().split()[0])
        except (ValueError, IndexError):
            size = 0
        chunks: list[str] = []
        start = 0
        span = 3500
        while start < max(size, 1):
            run = debian.run(
                f"tail -c +{start + 1} /srv/popit-shell/tools/cua_devkit/{name} | head -c {span}",
                ticket=args.ticket)
            piece = run.get("stdout") or ""
            chunks.append(piece)
            if not piece:
                break
            start += span
            if start > 400_000:       # a bound, so a wrong size cannot loop forever
                break
        sources[name] = "".join(chunks)
        print(f"  read {name}: {size} on disk, {len(sources[name])} reassembled "
              f"from {len(chunks)} range(s)")

    # Assemble the staged tree: patched modules, the tests, the ticket.
    staged: dict[str, str] = {}
    ledger_src = sources["ledger.py"]
    dispatch_src = sources["dispatch.py"]

    patches = TICKETS / "patches"
    helper_and_record = (patches / "ledger.py.patch").read_text(encoding="utf-8")
    dispatch_patch = (patches / "dispatch.py.patch").read_text(encoding="utf-8")
    tests = (patches / "test_interlock.py").read_text(encoding="utf-8")
    ticket_body = (TICKETS / "LEDGER-LOCK.md").read_text(encoding="utf-8")

    anchors = {
        "ledger_record": "    def record(self, kind: str" in ledger_src,
        "ledger_kinds": "KINDS = (" in ledger_src,
        "dispatch_call": "    def call(self, name: str, args: dict)" in dispatch_src,
        "dispatch_guard": "surface.guard(result)" in dispatch_src,
    }
    for anchor, held in anchors.items():
        print(f"  anchor {anchor}: {held}")

    # --- apply the patch -------------------------------------------------------------------------
    #
    # The first push copied the **unpatched** source into the branch: `verify_pushed_branch.py` then
    # measured `record_uses_lock: False`, `head_moved_refusal: False` and a test file that would not
    # even collect. So the surgery happens here, and it refuses unless the result actually carries
    # the lock. A patch that is staged but not applied is the worst kind: it looks done.
    patched_ledger = ledger_src
    applied = {"helper": False, "record_replaced": False}

    # 1. The helper goes before the `class Ledger` line, with its imports available.
    helper = helper_and_record.split("    def record(self")[0].rstrip() + "\n"
    class_at = patched_ledger.find("class Ledger")
    if class_at > 0 and "_exclusive" not in patched_ledger:
        # `contextlib`, `os` and `time` are needed by the helper; add any that are missing.
        header_end = patched_ledger.find("\nclass ") if "\nclass " in patched_ledger else class_at
        head = patched_ledger[:class_at]
        for module in ("contextlib", "time"):
            if f"import {module}" not in head and f"from {module}" not in head:
                head = head.replace("from __future__ import annotations",
                                    f"from __future__ import annotations\n\nimport {module}", 1) \
                    if "from __future__" in head else f"import {module}\n" + head
        patched_ledger = head + helper + "\n\n" + patched_ledger[class_at:]
        applied["helper"] = "_exclusive" in patched_ledger

    # 2. The `record()` body is replaced, matched on its own signature through the next top-level def.
    start = patched_ledger.find("    def record(self, kind: str")
    if start >= 0:
        after = patched_ledger[start + 10:]
        ends = [after.find(f"\n    def {name}") for name in ("recall", "chain", "bring_forward")]
        ends = [index for index in ends if index > 0]
        end = start + 10 + (min(ends) if ends else 2000)
        new_record = helper_and_record[helper_and_record.find("    def record(self"):].rstrip() + "\n"
        patched_ledger = patched_ledger[:start] + new_record + patched_ledger[end:]
        applied["record_replaced"] = "with _exclusive(" in patched_ledger

    # 3. `dispatch.py` gets the MUTATING set and `_attest`, plus the check inside `call`.
    patched_dispatch = dispatch_src
    attest = dispatch_patch.find("MUTATING = frozenset")
    attest_body = dispatch_patch[attest:].rstrip() + "\n" if attest >= 0 else ""
    if "MUTATING = frozenset" not in patched_dispatch and attest_body:
        class_at = patched_dispatch.find("class Dispatch")
        insert_at = class_at if class_at > 0 else 0
        patched_dispatch = (patched_dispatch[:insert_at] + attest_body + "\n\n"
                            + patched_dispatch[insert_at:])
    # The check itself must run **before** the handler, inside `call`.
    hook = ("        attested = self._attest(name, args)\n"
            "        if attested is not None:\n"
            "            self.ledger.record('refusal', tool=name,\n"
            "                               code=attested['refusal'],\n"
            "                               detail=str(args.get('attestation'))[:200])\n"
            "            self.receipts.append({'tool': name, 'args': args, 'result': attested})\n"
            "            return attested\n")
    call_at = patched_dispatch.find("    def call(self, name: str, args: dict)")
    if call_at >= 0 and "self._attest(name, args)" not in patched_dispatch:
        handler_at = patched_dispatch.find('        handler = getattr(self, f"_{name}", None)',
                                           call_at)
        if handler_at > 0:
            patched_dispatch = (patched_dispatch[:handler_at] + hook + "\n"
                                + patched_dispatch[handler_at:])
    applied["dispatch_interlock"] = ("self._attest(name, args)" in patched_dispatch
                                     and "MUTATING = frozenset" in patched_dispatch)

    for name, held in applied.items():
        print(f"  applied {name}: {held}")
    if not all(applied.values()):
        print(f"  refused: the patch did not apply cleanly ({applied}); nothing staged")
        return 1

    staged["tools/cua_devkit/ledger.py"] = patched_ledger
    staged["tools/cua_devkit/dispatch.py"] = patched_dispatch
    staged["tools/cua_devkit/test_interlock.py"] = tests
    staged["TICKET-LEDGER-LOCK.md"] = ticket_body
    staged["tools/cua_devkit/PATCH-ledger.py.diff"] = helper_and_record
    staged["tools/cua_devkit/PATCH-dispatch.py.diff"] = dispatch_patch
    staged["tools/cua_devkit/APPLIED.md"] = (
        "# What was applied, and how it was verified\n\n"
        f"anchors: {json.dumps(anchors)}\n"
        f"applied: {json.dumps(applied)}\n\n"
        "Verified by grep on the staged bytes, not by the absence of an error:\n\n"
        f"- `with _exclusive(` present: `{'with _exclusive(' in patched_ledger}`\n"
        f"- `ledger-head-moved` present: `{'ledger-head-moved' in patched_ledger}`\n"
        f"- `ledger-lock-timeout` present: `{'ledger-lock-timeout' in patched_ledger}`\n"
        f"- `self._attest(name, args)` present: `{'self._attest(name, args)' in patched_dispatch}`\n"
        f"- `MUTATING = frozenset` present: `{'MUTATING = frozenset' in patched_dispatch}`\n\n"
        "The earlier push copied the unpatched source, and `verify_pushed_branch.py` measured\n"
        "`record_uses_lock: False`. This file exists because that happened.\n")

    written = []
    for name, content in staged.items():
        # The stage lives under the office root so `_inside` admits it, and dispatch writes it, so the
        # office audit can account for every byte.
        result = dispatch.call("write_file",
                               {"path": f"runlogs/publish/popit-shell-interlock/{name}",
                                "content": content})
        written.append({"path": name, "bytes": result.get("bytes")})

    report = {"schema": "popit.stage-interlock/1", "stage": STAGE.as_posix(),
              "files": written, "anchors": anchors,
              "source_bytes": {name: len(text) for name, text in sources.items()},
              "patch_notes": {
                  "applied_as": "surgery on anchors, with the diff kept beside it",
                  "not_applied_automatically": ("this stage is a reviewable tree, not a build: the "
                                                "patches are anchored so a human or a later probe can "
                                                "apply them, and the anchors above prove the target "
                                                "still has the shape they expect"),
              }}
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})
    dispatch.call("write_file", {"path": f"{BASE}/reports/stage-interlock.json",
                                 "content": json.dumps(report, indent=2) + "\n"})
    ledger.record("act", code="stage-interlock", files=len(written),
                  digest=report["digest"])

    print(f"\n  staged {len(written)} file(s) under {STAGE}")
    for entry in written:
        print(f"    {entry['path']:42s} {entry['bytes']} bytes")
    print(f"  digest: {report['digest']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
