"""Write the whole-register canon digest into every owner AGENTS.md.

The digest is BLAKE3 over the register's own bytes, with its `Register digest` line
replaced by the fixed placeholder. The line sits at the end of the register. The
fixture block keeps its own Header digest; the audit block keeps its own Block digest.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import pathlib
import shlex
import subprocess
import sys

sys.path.insert(0, "F:/Documents/popit-shell")
import debian_view

GATE = pathlib.Path("F:/Documents/prose-fundamentals/tools/family_prose_gate.py")
spec = importlib.util.spec_from_file_location("family_prose_gate", GATE)
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)

EXPAND = {"<drive-F>": "F:", "<home>": "C:/Users/ala", "<legacy-home>": "D:/Users/alacrity"}
LEGACY = [
    "D:/Users/alacrity/Documents/citadel_compiler",
    "D:/Users/alacrity/Documents/Documents/deadlockpreview/Project8Staging",
    "D:/Users/alacrity/Documents/Documents/deadlockpreview/Project8Staging/Reduced_CSDK_10",
    "D:/Users/alacrity/Documents/open_deadlock_core",
    "D:/Users/alacrity/Documents/open_deadlock_core11",
    "D:/Users/alacrity/Documents/Reduced CSDK 10",
    "D:/Users/alacrity/Documents/Reduced_CSDK_12",
    "D:/Users/alacrity/Downloads/citadel_lua",
    "D:/Users/alacrity/Downloads/Community SDK 11",
    "D:/Users/alacrity/Downloads/Deadlock Compiler Assistant Tool",
    "D:/Users/alacrity/Downloads/Reduced_CSDK_12",
]
DEBIAN = [
    ("debian-popit-shell", "/home/alacrity/civilian-restore/AGENTS.md"),
    ("debian-cua-devkit", "/home/alacrity/cua-devkit/AGENTS.md"),
    ("debian-popit-driver", "/home/alacrity/popit-driver/AGENTS.md"),
]


def digest_register(text: str) -> str:
    line = "**Register digest:** `blake3:" + "0" * 64 + "`"
    candidate = text.rstrip("\n") + "\n" + line + "\n"
    payload = gate.REGISTER_DIGEST_LINE.sub(gate.REGISTER_PLACEHOLDER, candidate)
    import sys
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    from blake3_pure import blake3
    digest = "blake3:" + blake3(payload.encode("utf-8")).hexdigest()
    return gate.REGISTER_DIGEST_LINE.sub("**Register digest:** `" + digest + "`", candidate, count=1)


def desktop_paths() -> list[pathlib.Path]:
    inventory = json.loads(pathlib.Path("F:/Documents/prose-fundamentals/inventory.json").read_text(encoding="utf-8"))
    paths = []
    for project in inventory.get("projects") or []:
        if any(str(item.get("path", "")).upper() == "AGENTS.MD" for item in project.get("registers") or []):
            root = project.get("roster_root") or project.get("root") or ""
            for token, value in EXPAND.items():
                root = root.replace(token, value)
            paths.append(pathlib.Path(root.replace("\\", "/")) / "AGENTS.md")
    for root in LEGACY:
        paths.append(pathlib.Path(root) / "AGENTS.md")
    paths.append(pathlib.Path("F:/Documents/systems_orchestration_manager/AGENTS.md"))
    return sorted({path.resolve() for path in paths})


def scp(local: pathlib.Path, remote: str) -> subprocess.CompletedProcess:
    wsl_path = "/mnt/f/" + local.as_posix().split("F:/", 1)[1]
    command = (f"cd /root; /usr/bin/scp -o BatchMode=yes -o ConnectTimeout=5 "
               f"-i {shlex.quote(debian_view.KEY)} {shlex.quote(wsl_path)} "
               f"{shlex.quote('root@' + debian_view.HOST + ':' + remote)}")
    return subprocess.run(["wsl.exe", "-d", debian_view.DISTRO, "-u", "root", "--", "sh", "-c", command],
                          capture_output=True, text=True, **debian_view.WINDOWLESS)


files = desktop_paths()
print(f"desktop registers: {len(files)}")
for path in files:
    if not path.is_file():
        print(f"  absent {path}")
        continue
    before = path.read_text(encoding="utf-8", errors="replace")
    after = digest_register(before)
    if after != before:
        path.write_text(after, encoding="utf-8", newline="\n")
    hits, seen = gate.scan([path])
    print(f"  {path.parent.name}: findings {len(hits)}")
    for hit in hits[:3]:
        print(f"    {hit['rule']} {hit['text'][:70]}")

for name, remote in DEBIAN:
    data = debian_view._ssh(f"cat {shlex.quote(remote)}", binary=True).stdout
    if not data:
        print(f"{name}: read failed")
        continue
    before = data.decode("utf-8", "replace")
    after = digest_register(before)
    local = pathlib.Path("F:/Documents/systems_orchestration_manager/projects/prose-audit/debian-register") / f"{name}.md"
    local.parent.mkdir(parents=True, exist_ok=True)
    local.write_text(after, encoding="utf-8", newline="\n")
    hits, seen = gate.scan([local])
    print(f"{name}: findings {len(hits)}")
    if hits:
        for hit in hits[:3]:
            print(f"  {hit['rule']} {hit['text'][:70]}")
        continue
    result = scp(local, remote)
    if result.returncode != 0:
        print(f"  scp refused: {(result.stderr or result.stdout).strip()[:160]}")
        continue
    check = debian_view._ssh(f"sha256sum {shlex.quote(remote)}", binary=False)
    remote_sha = (check.stdout or "").strip().split()[0] if (check.stdout or "").strip() else "none"
    local_sha = hashlib.sha256(local.read_bytes()).hexdigest()
    print(f"  written {remote} match={remote_sha == local_sha}")
