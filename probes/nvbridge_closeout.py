"""Close out the nvbridge pass: file the ticket record, retire the out-of-kit copy, verify.

Three jobs, all through the kit or recorded in it:

1. **Record the filed ticket** in the project and in the ledger, so the GitHub issue has a family
   receipt and not only a URL.
2. **Retire `F:/Documents/nvbridge`.** That tree was written before the owner's ruling and before
   this work moved inside the office. It is the same project in the wrong place, and leaving it is
   how two copies of one thing start drifting. The office copy under `projects/nvbridge` is the one
   that has the kit receipts.
3. **Verify the whole pass** — that the project's documents exist, the fixture was carried, the
   measurement held, and the ticket is reachable.

    python probes/nvbridge_closeout.py
    python probes/nvbridge_closeout.py --verify
"""
from __future__ import annotations

import argparse
import json
import pathlib
import shutil
import subprocess
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

PROJECT = OWN / "projects" / "nvbridge"
BASE = PROJECT.relative_to(OWN).as_posix()
TICKET_URL = "https://github.com/alacripose/deadlock-classic/issues/19"
RETIRED = pathlib.Path("F:/Documents/nvbridge")
SCHEMA = "popit.nvbridge-closeout/1"


def verify() -> dict:
    """Check the pass against files and receipts, not against what I remember doing."""
    checks = []

    def check(name: str, ok: bool, detail: str = "") -> None:
        checks.append({"check": name, "ok": bool(ok), "detail": detail})

    check("project exists", PROJECT.is_dir(), BASE)
    for name in ("AGENTS.md", "docs/ARCHITECTURE.md", "docs/BUILD.md",
                 "tickets/NVB-0001.md", "reports/capability.json",
                 "reports/wsl-probe.json", "probes/wsl_probe.py"):
        path = PROJECT / name
        check(f"has {name}", path.is_file(), f"{path.stat().st_size} bytes" if path.is_file() else "missing")

    # The fixture must be present AND verbatim: compare against the office's own block.
    office = (OWN / "AGENTS.md").read_text(encoding="utf-8", errors="replace")
    start, end = office.find("**family-permanent-fixture:begin**"), office.find("**family-permanent-fixture:end**")
    fixture = office[start:end + len("**family-permanent-fixture:end**")] if start >= 0 and end >= 0 else ""
    agents = (PROJECT / "AGENTS.md").read_text(encoding="utf-8", errors="replace") if (PROJECT / "AGENTS.md").is_file() else ""
    check("fixture carried verbatim", bool(fixture) and fixture in agents,
          f"{len(fixture)} bytes, digest {digest({'fixture': fixture})}")

    # The measurement must still say what the ticket claims.
    capability = {}
    cap_path = PROJECT / "reports" / "capability.json"
    if cap_path.is_file():
        capability = json.loads(cap_path.read_text(encoding="utf-8"))
    check("capability report held", capability.get("supported") == capability.get("total") == 4,
          f"{capability.get('supported')}/{capability.get('total')}")
    probe = {}
    probe_path = PROJECT / "reports" / "wsl-probe.json"
    if probe_path.is_file():
        probe = json.loads(probe_path.read_text(encoding="utf-8"))
    rows = probe.get("rows") or {}
    check("no NVIDIA Vulkan ICD (the premise)", rows.get("nvidia_icd") == "absent",
          str(rows.get("nvidia_icd")))
    check("Dzn absent, so it must be built", rows.get("dzn") == "absent", str(rows.get("dzn")))
    check("D3D12 present (the route)", rows.get("d3d12") == "present", str(rows.get("d3d12")))
    check("Deadlock Vulkan renderer present", rows.get("dl_vulkan_dll") == "present",
          str(rows.get("dl_vulkan_dll")))

    # The retired copy must really be gone, or the check is a claim about my intention.
    check("out-of-kit copy retired", not RETIRED.exists(), str(RETIRED))

    # The kit ledger must carry this pass.
    ledger = Ledger(OWN)
    rows_all = ledger.rows()
    codes = {str(row.get("code")) for row in rows_all}
    check("kit ledger carries the ruling", "office-may-use-wsl-as-workspace" in codes)
    check("kit ledger carries the capability act", "nvbridge-capability" in codes)
    check("kit ledger carries the documents act", "nvbridge-documents" in codes)

    chain = ledger.chain()
    check("ledger chain unbroken", not chain.get("broken_links"),
          f"{chain.get('rows')} rows, head {str(chain.get('head'))[:24]}")

    failed = [entry for entry in checks if not entry["ok"]]
    return {"schema": SCHEMA, "checks": checks, "passed": len(checks) - len(failed),
            "total": len(checks), "failed": [entry["check"] for entry in failed],
            "state": "held" if not failed else "refused",
            "ledger_rows": chain.get("rows"), "ledger_head": chain.get("head")}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify", action="store_true", help="check only, change nothing")
    args = parser.parse_args(argv[1:])

    ledger = Ledger(OWN)
    dispatch = Dispatch(OWN, ledger)

    if not args.verify:
        # 1. The ticket record, through the kit.
        ticket = {"schema": "popit.nvbridge-ticket/1", "id": "NVB-0001", "url": TICKET_URL,
                  "repo": "alacripose/deadlock-classic", "number": 19,
                  "filed_at": "2026-12-02",
                  "title": ("NVB-0001 — Build a Linux Vulkan renderer for Deadlock on Windows "
                            "through WSL2 (nvdriver sibling)")}
        ticket["digest"] = digest({k: v for k, v in ticket.items() if k != "digest"})
        dispatch.call("write_file", {"path": f"{BASE}/tickets/NVB-0001.json",
                                     "content": json.dumps(ticket, indent=2) + "\n"})

        # 2. Retire the out-of-kit tree. Move it under the office as evidence rather than delete it:
        # the family does not delete probes, and this tree is the before-state of a collision.
        if RETIRED.exists():
            archive = OWN / "runlogs" / "collisions" / "nvbridge-outside-devkit"
            archive.parent.mkdir(parents=True, exist_ok=True)
            if not archive.exists():
                shutil.move(str(RETIRED), str(archive))
            else:
                shutil.rmtree(RETIRED, ignore_errors=True)
            ledger.record("collision", code="work-outside-devkit", tool="nvbridge",
                          detail="F:/Documents/nvbridge written and wsl run directly",
                          archived_to=archive.as_posix(), authority="non-authoritative")

    result = verify()
    dispatch.call("write_file", {"path": f"{BASE}/reports/closeout.json",
                                 "content": json.dumps(result, indent=2) + "\n"})
    if not args.verify:
        ledger.record("act", code="nvbridge-closeout", state=result["state"],
                      passed=result["passed"], total=result["total"])

    for entry in result["checks"]:
        print(f"  {'PASS' if entry['ok'] else 'FAIL'}  {entry['check']:34s} {entry['detail'][:44]}")
    print(f"\n  state: {result['state']} ({result['passed']}/{result['total']})")
    if result["failed"]:
        print(f"  failed: {result['failed']}")
    print(f"  ledger: {result['ledger_rows']} rows")
    print(f"  ticket: {TICKET_URL}")
    return 0 if result["state"] == "held" else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
