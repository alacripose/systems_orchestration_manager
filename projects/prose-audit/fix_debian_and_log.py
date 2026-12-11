"""Byte-exact Debian reads and the current rows from the post-fix sweep log."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import pathlib
import re
import shutil
import sys

FUND = pathlib.Path("F:/Documents/prose-fundamentals")
SWEEP = FUND / "sweep.json"
INVENTORY = FUND / "inventory.json"
LOG = pathlib.Path("F:/Documents/systems_orchestration_manager/projects/prose-audit/sweep2.log")
GATE = FUND / "tools" / "family_prose_gate.py"

spec = importlib.util.spec_from_file_location("family_prose_gate", GATE)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

body = json.loads(SWEEP.read_text(encoding="utf-8"))
inventory = json.loads(INVENTORY.read_text(encoding="utf-8"))
by_name = {row["name"]: row for row in body["desktop"]}

current = re.compile(r"^(\S+)\s+(refused|no-prose|project-error)\s+strings=\s*(\d+)\s+findings=\s*(\d+)")
for line in LOG.read_text(encoding="utf-8").splitlines():
    match = current.match(line)
    if not match or match.group(1) not in by_name:
        continue
    row = by_name[match.group(1)]
    row["state"] = match.group(2)
    row["prose_strings"] = int(match.group(3))
    row["findings"] = int(match.group(4))

sys.path.insert(0, "F:/Documents/popit-shell")
import debian_view

work = FUND / "debian-copy"
work.mkdir(parents=True, exist_ok=True)
debian = []
for item in inventory.get("debian") or []:
    name, root = item.get("name"), item.get("root")
    remote = f"{root}/AGENTS.md"
    head = debian_view._ssh(f"wc -lc {remote}; sha256sum {remote}")
    host_digest = (head.stdout or "").split()[-2] if head.stdout else ""
    got = debian_view._ssh(f"cat {remote}", binary=True)
    data = got.stdout or b""
    if got.returncode != 0 or not data:
        debian.append({"name": name, "root": root, "state": "refused",
                       "code": "debian-register-unread",
                       "detail": (got.stderr or "empty read")[-300:],
                       "findings": None, "prose_strings": 0})
        continue
    digest = hashlib.sha256(data).hexdigest()
    local = work / f"{name}.md"
    local.write_bytes(data)
    text = data.decode("utf-8", errors="replace")
    hits, seen = module.scan([local])
    debian.append({"name": name, "root": root, "path": remote,
                   "state": "pass" if not hits else "refused",
                   "code": "" if not hits else "prose-refused",
                   "findings": len(hits), "prose_strings": seen,
                   "sha256": digest, "host_sha256": host_digest,
                   "sha256_matches": digest == host_digest,
                   "lines": text.count("\n") + (0 if text.endswith("\n") else 1),
                   "bytes": len(data)})
shutil.rmtree(work, ignore_errors=True)

body["debian"] = debian
counts: dict[str, int] = {}
for row in body["desktop"]:
    counts[row["state"]] = counts.get(row["state"], 0) + 1
body["counts"] = counts
body["findings"] = sum(int(row.get("findings") or 0) for row in body["desktop"])
body["refused"] = [row["name"] for row in body["desktop"] if row["state"] != "pass"]
body["debian_refused"] = [row["name"] for row in debian if row.get("state") != "pass"]
SWEEP.write_text(json.dumps(body, indent=2) + "\n", encoding="utf-8")

for row in debian:
    print(f"{row['name']:<28} {row['state']:<9} strings={row['prose_strings']:>5} "
          f"findings={row['findings']:>5} sha256_match={row.get('sha256_matches')} "
          f"bytes={row.get('bytes')}")
print(f"desktop={len(body['desktop'])} findings={body['findings']} counts={counts}")
print(f"debian={len(debian)} refused={len(body['debian_refused'])}")
