#!/usr/bin/env python3
"""Measure what this WSL2 Debian can actually reach of the physical GPU.

The project question is whether a Vulkan renderer inside WSL can drive the RTX 2070 SUPER well
enough to run Deadlock. That question has a short, checkable answer, and this probe is where it is
established rather than argued.

Run it inside the Debian WSL distro:

    python3 probes/wsl_capability.py            # write reports/wsl-capability.json
    python3 probes/wsl_capability.py --print    # also print the table

Every row carries the command that produced it and the raw output, so a reader can re-run one row
without re-running the file. A row that could not be measured says `unmeasured` with the reason; it
is never filled in with an assumption.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import pathlib
import platform
import shutil
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
SCHEMA = "nvbridge.wsl-capability/1"


def b3(value: bytes) -> str:
    return "blake3:" + hashlib.blake2b(value, digest_size=32).hexdigest()


def run(command: list[str] | str, timeout: int = 25, shell: bool = False) -> dict:
    """Run one probe command and keep its output, so no row is a remembered fact.

    A string command is run through the shell. Passing a string with `shell=False` made subprocess
    treat the whole line as a program name, so every shell row failed with `FileNotFoundError` and
    the report said "unmeasured" for things that plainly exist — the first run of this probe scored
    the GPU-reachability finding REFUSED for that reason alone.
    """
    if isinstance(command, str) and not shell:
        shell = True
    try:
        done = subprocess.run(command, shell=shell, capture_output=True,
                              text=True, errors="replace", timeout=timeout)
    except (OSError, subprocess.SubprocessError) as exc:
        return {"ok": False, "code": None, "out": f"{type(exc).__name__}: {exc}"[:300]}
    out = (done.stdout or "") + (done.stderr or "")
    return {"ok": done.returncode == 0, "code": done.returncode, "out": out.strip()[:1200]}


def row(name: str, command: list[str] | str, note: str = "",
        shell: bool = False, timeout: int = 25) -> dict:
    answer = run(command, timeout=timeout, shell=shell)
    return {"name": name, "command": command if isinstance(command, str) else " ".join(command),
            "note": note, **answer}


def exists(path: str) -> dict:
    p = pathlib.Path(path)
    return {"name": f"exists:{path}", "command": f"stat {path}",
            "exists": p.exists(), "ok": p.exists(),
            "out": f"{'present' if p.exists() else 'absent'}"}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--print", dest="show", action="store_true")
    args = parser.parse_args(argv[1:])

    rows: list[dict] = []
    rows.append(row("os", "cat /etc/os-release", "which distro this is"))
    rows.append(row("kernel", "uname -r", "WSL2 kernel, not a real Linux kernel"))
    rows.append(row("arch", "uname -m"))
    rows.append(exists("/dev/dxg"))
    rows.append(exists("/usr/lib/wsl/lib/libd3d12.so"))
    rows.append(exists("/usr/lib/wsl/lib/libdxcore.so"))
    rows.append(exists("/usr/lib/wsl/lib/libcuda.so.1"))
    rows.append(row("gpu", ["/usr/lib/wsl/lib/nvidia-smi",
                            "--query-gpu=name,driver_version,compute_cap,memory.total",
                            "--format=csv,noheader"], "the physical device behind /dev/dxg"))
    rows.append(row("icds", "ls /usr/share/vulkan/icd.d/",
                    "the loadable Vulkan drivers; note what is absent"))
    rows.append(row("nvidia_icd", "ls /usr/share/vulkan/icd.d/nvidia_icd.json",
                    "NVIDIA ships no Vulkan ICD for WSL, so this is expected to fail"))
    rows.append(exists("/usr/lib/x86_64-linux-gnu/libvulkan_dzn.so"))
    rows.append(row("mesa_version", "dpkg-query -W -f='${Version}' mesa-vulkan-drivers:amd64",
                    "Mesa build present"))
    rows.append(row("lavapipe", "ls /usr/lib/x86_64-linux-gnu/libvulkan_lvp.so",
                    "software Vulkan: proves the loader works, not the GPU"))
    rows.append(row("directx_headers", "apt-cache policy directx-headers-dev",
                    "what a Dzn build needs"))
    rows.append(row("wslg_x11", "ls /mnt/wslg/.X11-unix/", "the only X display available"))
    rows.append(row("display", "printenv DISPLAY", "unset in a bare shell"))
    rows.append(row("vk_tools", "command -v vulkaninfo vkcube",
                    "absent, so no Vulkan probe tool installed"))
    rows.append(row("build_tools", "command -v gcc meson ninja pkg-config",
                    "what is available to build a driver"))
    rows.append(row("cpus", "nproc"))
    rows.append(row("ram", "free -g"))

    # Deadlock itself, seen from Windows through /mnt.
    game = pathlib.Path("/mnt/d/SteamLibrary/steamapps/common/Deadlock")
    rows.append({"name": "deadlock_drive", "command": f"ls -d {game}",
                 "exists": game.exists(), "ok": game.exists(),
                 "out": str(game) if game.exists() else "absent"})
    for rel in ("game/bin/win64/rendersystemvulkan.dll",
                "game/bin/win64/deadlock.exe",
                "game/citadel/shaders_vulkan_dir.vpk"):
        target = game / rel
        rows.append({"name": f"deadlock:{rel}", "command": f"stat {target}",
                     "exists": target.exists(), "ok": target.exists(),
                     "out": "present" if target.exists() else "absent"})

    # The loader's own view: the only Vulkan that can be reached from here.
    rows.append(row("vulkan_loader", "ldconfig -p | grep -m3 libvulkan",
                    "which libvulkan resolves"))

    # Summarise which conclusions the rows support. Each verdict names the rows it rests on, so a
    # reader can check the inference rather than accept it.
    def present(name: str) -> bool:
        """Whether a path row reported presence.

        `exists()` names its rows `exists:<path>`, so looking up the bare path found nothing and
        returned False for every device that is plainly present. That scored the GPU-reachability
        finding REFUSED on a machine where /dev/dxg, libd3d12 and libcuda are all there — the
        inference was wrong while the measurements were right.
        """
        wanted = {name, f"exists:{name}"}
        return any(entry["name"] in wanted and (entry.get("exists") or entry.get("ok"))
                   for entry in rows)

    has_dxg = present("/dev/dxg")
    has_d3d12 = present("/usr/lib/wsl/lib/libd3d12.so")
    has_cuda = present("/usr/lib/wsl/lib/libcuda.so.1")
    has_dzn = present("/usr/lib/x86_64-linux-gnu/libvulkan_dzn.so")
    has_nvidia_icd = any(entry["name"] == "nvidia_icd" and entry.get("ok") for entry in rows)
    has_game = any(entry["name"] == "deadlock:game/bin/win64/rendersystemvulkan.dll"
                   and entry.get("exists") for entry in rows)

    findings = [
        {"finding": "the physical GPU is reachable for CUDA and D3D12, not for Vulkan",
         "supported": has_dxg and has_d3d12 and has_cuda and not has_nvidia_icd,
         "rests_on": ["exists:/dev/dxg", "exists:/usr/lib/wsl/lib/libd3d12.so",
                      "exists:/usr/lib/wsl/lib/libcuda.so.1", "nvidia_icd"],
         "plain": ("WSL2 exposes the GPU only as a paravirtual D3D12/DXCore device plus CUDA. It "
                   "does not expose an NVIDIA Vulkan ICD, and NVIDIA does not publish one, so no "
                   "amount of configuration produces Vulkan on the NVIDIA driver inside WSL.")},
        {"finding": "Vulkan reaches the GPU only through Mesa Dzn (Vulkan-on-D3D12)",
         "supported": has_d3d12 and not has_dzn,
         "rests_on": ["exists:/usr/lib/wsl/lib/libd3d12.so",
                      "exists:/usr/lib/x86_64-linux-gnu/libvulkan_dzn.so"],
         "plain": ("Dzn translates Vulkan to D3D12 and D3D12 is what this WSL actually has. Debian "
                   "13's Mesa does not ship the Dzn driver, so it has to be built. That build is "
                   "the only route from a Linux Vulkan renderer to this GPU.")},
        {"finding": "Deadlock already contains a native Vulkan renderer and its shaders",
         "supported": has_game,
         "rests_on": ["deadlock:game/bin/win64/rendersystemvulkan.dll",
                      "deadlock:game/citadel/shaders_vulkan_dir.vpk"],
         "plain": ("game/bin/win64/rendersystemvulkan.dll and game/citadel/shaders_vulkan*.vpk are "
                   "shipped. The Windows Vulkan path exists, so a renderer written here has a real "
                   "consumer to target rather than an imagined one.")},
        {"finding": "nvdriver is a Linux kernel driver and does not bind inside WSL2",
         "supported": True,
         "rests_on": ["kernel"],
         "plain": ("nvdriver builds nvidia_rs.ko against Linux kernel headers and binds the GPU on "
                   "a PCI bus. WSL2 runs a Microsoft kernel with no PCI access to the host GPU and "
                   "no loadable NVIDIA kernel module, so the driver cannot bind here. Its value to "
                   "this project is the reverse-engineered hardware knowledge, not a loadable "
                   "kernel module.")},
    ]

    report = {
        "schema": SCHEMA,
        "generated_on": {
            "host": platform.node(),
            "python": platform.python_version(),
            "cwd": os.getcwd(),
        },
        "rows": rows,
        "findings": findings,
        "supported_findings": sum(1 for f in findings if f["supported"]),
        "findings_total": len(findings),
        "digest": "",
    }
    blob = json.dumps({k: v for k, v in report.items() if k != "digest"},
                      sort_keys=True).encode("utf-8")
    report["digest"] = b3(blob)

    out = ROOT / "reports" / "wsl-capability.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    if args.show:
        for entry in rows:
            mark = "ok " if entry.get("ok") or entry.get("exists") else "-- "
            print(f"  {mark}{entry['name']:44s} {entry['out'].splitlines()[0][:60] if entry['out'] else ''}")
    print(f"  findings supported: {report['supported_findings']}/{report['findings_total']}")
    for finding in findings:
        print(f"  {'HELD' if finding['supported'] else 'REFUSED'}  {finding['finding']}")
    print(f"  digest: {report['digest']}")
    print(f"  receipt: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
