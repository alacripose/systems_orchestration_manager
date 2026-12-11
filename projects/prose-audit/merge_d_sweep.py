"""Scan the eleven D: roots in separate processes, read the Debian registers, merge the rows."""
from __future__ import annotations

import importlib.util
import json
import pathlib
import subprocess
import sys

FUND = pathlib.Path("F:/Documents/prose-fundamentals")
OFFICE = pathlib.Path("F:/Documents/systems_orchestration_manager/projects/prose-audit")
SWEEP = FUND / "sweep.json"
INVENTORY = FUND / "inventory.json"
SCAN = OFFICE / "scan_one.py"


def resolve(root: str) -> str:
    return (str(root or "").replace("<drive-F>", "F:")
            .replace("<home>", "C:/Users/ala")
            .replace("<legacy-home>", "D:/Users/alacrity")
            .replace("\\", "/"))


def main() -> int:
    body = json.loads(SWEEP.read_text(encoding="utf-8"))
    inventory = json.loads(INVENTORY.read_text(encoding="utf-8"))
    legacy = [project for project in inventory.get("projects") or []
              if str(project.get("roster_root") or "").startswith("<legacy-home>")]
    fresh = {}
    for project in legacy:
        name = project.get("name")
        root = resolve(project.get("roster_root") or "")
        print(f"scan {name} {root}", flush=True)
        try:
            proc = subprocess.run([sys.executable, str(SCAN), root], capture_output=True,
                                  text=True, timeout=180, encoding="utf-8", errors="replace")
        except subprocess.TimeoutExpired:
            fresh[name] = {"name": name, "root": root, "state": "project-error",
                           "code": "project-scan-timeout", "detail": "180 seconds",
                           "findings": 0, "prose_strings": 0}
            continue
        if proc.returncode != 0:
            fresh[name] = {"name": name, "root": root, "state": "project-error",
                           "code": "project-scan-failed",
                           "detail": (proc.stderr or proc.stdout or "")[-300:],
                           "findings": 0, "prose_strings": 0}
            continue
        row = json.loads(proc.stdout.strip().splitlines()[-1])
        row["name"] = name
        row["roster_root"] = project.get("roster_root")
        row["root"] = root
        fresh[name] = row
        print(f"  {name} {row['state']} strings={row['prose_strings']} findings={row['findings']}",
              flush=True)

    body["desktop"] = [fresh.get(row["name"], row) for row in body["desktop"]]

    spec = importlib.util.spec_from_file_location("sweep", FUND / "tools" / "sweep.py")
    sweep = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sweep)
    body["debian"] = sweep.debian_rows(inventory)

    counts: dict[str, int] = {}
    for row in body["desktop"]:
        counts[row["state"]] = counts.get(row["state"], 0) + 1
    body["counts"] = counts
    body["findings"] = sum(int(row.get("findings") or 0) for row in body["desktop"])
    body["refused"] = [row["name"] for row in body["desktop"] if row["state"] != "pass"]
    body["debian_refused"] = [row["name"] for row in body["debian"]
                              if row.get("state") != "pass"]
    SWEEP.write_text(json.dumps(body, indent=2) + "\n", encoding="utf-8")

    for row in body["desktop"]:
        if row["name"] in fresh:
            print(f"{row['name']:<28} {row['state']:<14} strings={row['prose_strings']:>5} "
                  f"findings={row['findings']:>5}")
    for row in body["debian"]:
        print(f"{row['name']:<28} {row['state']:<9} strings={row['prose_strings']:>5} "
              f"findings={row['findings']:>5} sha256_match={row.get('sha256_matches')}")
    print(f"desktop={len(body['desktop'])} findings={body['findings']} counts={counts}")
    print(f"debian={len(body['debian'])} refused={len(body['debian_refused'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
