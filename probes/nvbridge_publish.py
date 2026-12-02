"""Publish projects/nvbridge to its own repository.

The objective asks for a repo. The office is a private checkout of the systems orchestration manager;
nvbridge is a public sibling project and gets its own history, so this assembles exactly the project
directory into a fresh git repository and pushes it.

Two things are deliberately excluded:

  * **The Mesa build tree.** It lives in the WSL distro at `/srv/nvbridge` and is ~1 GB of objects.
    What belongs in the repo is the probe that builds it, not the output.
  * **Any game file.** The project reads `rendersystemvulkan.dll`'s import names as a measurement
    target and never copies a byte of Deadlock into a repository.

    python probes/nvbridge_publish.py
    python probes/nvbridge_publish.py --dry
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

from devkit.ledger import Ledger, digest  # noqa: E402

PROJECT = OWN / "projects" / "nvbridge"
STAGE = OWN / "runlogs" / "publish" / "nvbridge"
REMOTE = "https://github.com/alacripose/nvbridge.git"
GITIGNORE = """# The Mesa build tree lives in the WSL distro (/srv/nvbridge); what belongs here is the probe that
# builds it, not a gigabyte of build objects.
mesa/
mesa-mesa-*/
build/
*.o
*.a
*.so

# No game files are ever copied into this repository. The project reads the Vulkan renderer's import
# names as a measurement target; it does not ship, modify or redistribute Deadlock.
*.dll
*.vpk
*.exe

__pycache__/
*.pyc
"""


def git(args: list[str], cwd: pathlib.Path) -> dict:
    done = subprocess.run(["git", *args], cwd=str(cwd), capture_output=True, text=True,
                          errors="replace", timeout=300)
    return {"ok": done.returncode == 0, "code": done.returncode,
            "out": ((done.stdout or "") + (done.stderr or "")).strip()[-700:]}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry", action="store_true")
    args = parser.parse_args(argv[1:])

    files = sorted(path for path in PROJECT.rglob("*")
                   if path.is_file() and "__pycache__" not in path.parts)
    total = sum(path.stat().st_size for path in files)
    if args.dry:
        print(f"  would publish {len(files)} files, {total} bytes")
        for path in files:
            print(f"    {path.relative_to(PROJECT).as_posix()}")
        return 0

    if STAGE.is_dir():
        shutil.rmtree(STAGE)
    STAGE.mkdir(parents=True)
    for path in files:
        target = STAGE / path.relative_to(PROJECT)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, target)
    (STAGE / ".gitignore").write_text(GITIGNORE, encoding="utf-8")

    steps = [
        git(["init", "-q", "-b", "main"], STAGE),
        git(["-c", "user.email=lattice@family", "-c", "user.name=Lattice",
             "add", "-A"], STAGE),
        git(["-c", "user.email=lattice@family", "-c", "user.name=Lattice",
             "commit", "-q", "-m",
             "nvbridge: a Linux Vulkan renderer built in WSL2 through Mesa Dzn\n\n"
             "Gates 1-3 held: the driver builds from Mesa 25.0.7 source, the loader enumerates the\n"
             "physical RTX 2070 SUPER through D3D12 (DRIVER_ID_MESA_DOZEN), and an XCB swapchain\n"
             "presents 17 frames with every VkResult VK_SUCCESS.\n\n"
             "Gate 4 is blocked by measurement: Deadlock's rendersystemvulkan.dll references Vulkan\n"
             "1.3 entry points and ray tracing, while Dzn advertises apiVersion 1.2.305. The 1.3\n"
             "features are advertised and the 1.3 symbols are not exported, so the capability\n"
             "exists and is unreachable."], STAGE),
        git(["remote", "add", "origin", REMOTE], STAGE),
        git(["push", "-q", "-u", "origin", "main"], STAGE),
    ]

    published = [step for step in steps if step["ok"]]
    ledger = Ledger(OWN)
    record = {"schema": "popit.nvbridge-publish/1", "remote": REMOTE,
              "files": len(files), "bytes": total,
              "staged": STAGE.as_posix(),
              "steps": [{"ok": step["ok"], "out": step["out"][-300:]} for step in steps],
              "pushed": all(step["ok"] for step in steps),
              "excluded": ["mess build tree", "game files"]}
    record["digest"] = digest({k: v for k, v in record.items() if k != "digest"})
    ledger.record("act", code="nvbridge-publish", files=len(files), bytes=total,
                  pushed=record["pushed"], remote=REMOTE, digest=record["digest"])

    print(f"  files: {len(files)}  bytes: {total}")
    for index, step in enumerate(steps):
        print(f"  step {index}: {'ok' if step['ok'] else 'FAILED'} {step['out'][-140:]}")
    print(f"  pushed: {record['pushed']}")
    print(f"  remote: {REMOTE}")
    return 0 if record["pushed"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
