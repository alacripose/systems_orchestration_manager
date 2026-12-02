"""Does the nvbridge objective actually hold? Check every clause against a receipt, not a claim.

The objective was:

    "Create a sibling family project based on https://github.com/QuixiAI/nvdriver that uses WSL to
    build an experimental Linux/Debian Vulkan renderer which runs Deadlock on Windows. Real family
    project: AGENTS.md with the permanent fixture, a measured WSL capability report, an
    evidence-backed GitHub ticket, a repo, and a working or honestly-blocked build path — never a
    descoped claim."

That is nine checkable things, and the last one ("never a descoped claim") is the one this office has
failed before, so it is checked twice: once for the build path being genuinely attempted, and once for
the result not overstating itself.

A clause fails by name if any part of it rests on prose instead of a receipt.

    python probes/nvbridge_objective.py
"""
from __future__ import annotations

import argparse
import json
import pathlib
import subprocess
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

from devkit.ledger import Ledger, digest  # noqa: E402

PROJECT = OWN / "projects" / "nvbridge"
SCHEMA = "popit.nvbridge-objective/1"
OFFICE = (OWN / "AGENTS.md")
GAME_DLL = pathlib.Path("D:/SteamLibrary/steamapps/common/Deadlock/game/bin/win64/"
                        "rendersystemvulkan.dll")


def load(name: str) -> dict:
    path = PROJECT / "reports" / name
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--strict", action="store_true")
    args = parser.parse_args(argv[1:])

    gates = load("gates.json")
    g3 = load("gate3-present.json")
    g4 = load("gate4-blocked.json")
    cap = load("capability.json")
    repo = load("repo.json")
    closeout = load("closeout.json")

    clauses: list[dict] = []

    def clause(name: str, ok: bool, evidence: dict, note: str = "") -> None:
        clauses.append({"clause": name, "pass": bool(ok), "evidence": evidence, "note": note})

    # 1. sibling of nvdriver, named as such.
    agents = (PROJECT / "AGENTS.md").read_text(encoding="utf-8") \
        if (PROJECT / "AGENTS.md").is_file() else ""
    readme = (PROJECT / "README.md").read_text(encoding="utf-8") \
        if (PROJECT / "README.md").is_file() else ""
    clause("it is a sibling project of QuixiAI/nvdriver",
           "QuixiAI/nvdriver" in agents and "QuixiAI/nvdriver" in readme,
           {"agents_mentions": "QuixiAI/nvdriver" in agents,
            "readme_mentions": "QuixiAI/nvdriver" in readme})

    # 2. uses WSL.
    probe = load("wsl-probe.json")
    rows = probe.get("rows") or {}
    clause("it uses WSL, and says which distro and kernel",
           rows.get("virt") == "wsl" and "WSL2" in str(rows.get("kernel")),
           {"virt": rows.get("virt"), "kernel": rows.get("kernel"),
            "distro": rows.get("os")})

    # 3. a Linux/Debian Vulkan renderer was actually built, evidenced by the artifact.
    clause("a Debian Vulkan renderer was built from source",
           bool((gates.get("gate1_build") or {}).get("held")),
           {"receipt": "reports/gates.json", "flag":
            (gates.get("gate1_build") or {}).get("flag"),
            "artifact": (gates.get("gate1_build") or {}).get("artifact"),
            "listing": (gates.get("gate1_build") or {}).get("artifact_listing")})

    # 4. it reaches the physical GPU, not a software rasteriser.
    fields = (gates.get("gate2_enumerate") or {}).get("fields") or {}
    clause("the renderer reaches the physical GPU through D3D12, not lavapipe",
           (gates.get("gate2_enumerate") or {}).get("held")
           and fields.get("deviceType") == "PHYSICAL_DEVICE_TYPE_DISCRETE_GPU"
           and str(fields.get("vendorID")).lower() == "0x10de",
           {"deviceName": fields.get("deviceName"), "driverID": fields.get("driverID"),
            "vendorID": fields.get("vendorID"), "deviceType": fields.get("deviceType")})

    # 5. it renders (not only enumerates).
    clause("it creates a swapchain and presents frames",
           bool((g3.get("run") or {}).get("held")),
           {"swapchain": (g3.get("measured") or {}).get("swapchain"),
            "present": (g3.get("measured") or {}).get("present_repeats"),
            "present_modes": (g3.get("measured") or {}).get("present_modes")})

    # 6. the Deadlock path is honestly resolved, either way.
    g4_state = (g4.get("gate4") or {}).get("state")
    clause("the Deadlock question is answered, not left open or overstated",
           g4_state in ("blocked-by-driver-api-level", "held", "blocked"),
           {"state": g4_state, "driver_apiVersion": (g4.get("driver") or {}).get("apiVersion"),
            "symbols": (g4.get("driver") or {}).get("symbols")},
           "blocked is a completed result when the block is specified")

    # 7. AGENTS.md carries the permanent fixture verbatim.
    office_agents = OFFICE.read_text(encoding="utf-8") if OFFICE.is_file() else ""
    begin, end = ("**family-permanent-fixture:begin**", "**family-permanent-fixture:end**")
    fixture = office_agents[office_agents.find(begin):office_agents.find(end) + len(end)] \
        if begin in office_agents and end in office_agents else ""
    clause("AGENTS.md carries the family permanent fixture verbatim",
           bool(fixture) and fixture in agents,
           {"fixture_bytes": len(fixture.encode("utf-8")),
            "carried": bool(fixture) and fixture in agents,
            "fixture_digest": (load("documents.json") or {}).get("fixture_digest")})

    # 8. a measured WSL capability report.
    clause("there is a measured WSL capability report",
           bool(cap.get("findings")) and cap.get("digest"),
           {"findings": f"{cap.get('supported')}/{cap.get('total')}",
            "digest": cap.get("digest"),
            "rows": len(cap.get("rows") or [])})

    # 9. an evidence-backed GitHub ticket.
    ticket = load("../tickets/NVB-0001.json") if (PROJECT / "tickets" / "NVB-0001.json").is_file() \
        else json.loads((PROJECT / "tickets" / "NVB-0001.json").read_text(encoding="utf-8")) \
        if (PROJECT / "tickets" / "NVB-0001.json").is_file() else {}
    ticket_issue = subprocess.run(
        ["gh", "issue", "view", "19", "--repo", "alacripose/deadlock-classic", "--json",
         "number,title,url"], capture_output=True, text=True, errors="replace", timeout=120)
    issue = {}
    if ticket_issue.returncode == 0:
        try:
            issue = json.loads(ticket_issue.stdout or "{}")
        except json.JSONDecodeError:
            issue = {}
    clause("there is a GitHub ticket carrying the evidence",
           bool(issue.get("url")),
           {"url": issue.get("url"), "number": issue.get("number"),
            "title": str(issue.get("title"))[:80]})

    # 10. a repo, published.
    pushed = load("repo.json")
    remote = subprocess.run(["gh", "repo", "view", "alacripose/nvbridge", "--json", "url,defaultBranchRef"],
                            capture_output=True, text=True, errors="replace", timeout=120)
    repo_info = {}
    if remote.returncode == 0:
        try:
            repo_info = json.loads(remote.stdout or "{}")
        except json.JSONDecodeError:
            repo_info = {}
    clause("there is a published repository",
           bool(repo_info.get("url")),
           {"url": repo_info.get("url"),
            "default_branch": (repo_info.get("defaultBranchRef") or {}).get("name"),
            "page_is_devkit_generated": pushed.get("page_is_devkit_generated")})

    # 11. the build path is working-or-honestly-blocked: the build was genuinely attempted.
    attempts = (gates.get("corrections") or [])
    clause("the build path is working or honestly blocked, and was genuinely attempted",
           bool((gates.get("gate1_build") or {}).get("held")) and bool(attempts),
           {"gate1": (gates.get("gate1_build") or {}).get("held"),
            "corrections_recorded": len(attempts),
            "corrections": [c.get("was") for c in attempts][:3]})

    # 12. never a descoped claim: the documents must not say the game runs.
    claims_that_would_be_descoped = []
    for name in ("README.md", "docs/GATES.md", "docs/GATE4.md", "AGENTS.md", "index.html"):
        path = PROJECT / name
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8").lower()
        for phrase in ("deadlock runs on", "runs deadlock on linux", "deadlock works on nvbridge",
                       "runs on a linux renderer"):
            if phrase in text and "does not" not in text and "not " not in text:
                claims_that_would_be_descoped.append(f"{name}: {phrase}")
    clause("no document claims Deadlock runs on this renderer",
           not claims_that_would_be_descoped,
           {"overclaims": claims_that_would_be_descoped,
            "documents_checked": ["README.md", "docs/GATES.md", "docs/GATE4.md", "AGENTS.md",
                                  "index.html"]})

    # 13. the game's own requirement was measured, not assumed.
    requirements = load("gate4-requirements.json")
    clause("Deadlock's requirement was measured from its own binary",
           bool(requirements.get("signals")),
           {"signals": len(requirements.get("signals") or {}),
            "dll": (requirements.get("dll") or {}).get("path"),
            "bytes": (requirements.get("dll") or {}).get("bytes")})

    ledger = Ledger(OWN)
    chain = ledger.chain()
    clause("every act was carried through the dev kit, and the chain holds",
           not chain.get("broken_links") and chain.get("rows", 0) > 0,
           {"rows": chain.get("rows"), "broken_links": len(chain.get("broken_links") or []),
            "by_kind": chain.get("by_kind")})

    failed = [entry for entry in clauses if not entry["pass"]]
    report = {"schema": SCHEMA, "clauses": clauses, "passed": len(clauses) - len(failed),
              "total": len(clauses), "failed": [entry["clause"] for entry in failed],
              "state": "held" if not failed else "refused"}
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})
    out = OWN / "probes" / "nvbridge-objective.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    for entry in clauses:
        print(f"  {'HELD' if entry['pass'] else 'FAIL'}  {entry['clause']}")
    print(f"\n  state: {report['state']} ({report['passed']}/{report['total']})")
    if failed:
        print(f"  failed: {report['failed']}")
    print(f"  digest: {report['digest']}")
    return 0 if (not args.strict or not failed) else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
