"""Drive the nvbridge work through the dev kit instead of around it.

An earlier pass wrote `F:/Documents/nvbridge` and ran `wsl -d Debian` directly. Those were office
acts made outside the kit, which is what the fixture calls `work-outside-devkit`. The owner has since
ruled that office acts may use WSL as a workspace, so the workspace is legitimate — but the *act* still
has to be carried by the kit, and a second direct write after a collision is still a collision.

So the work moves inside this office, and every step is a `Dispatch.call`:

  * `write_file` — the project's documents, written through the kit's one sandboxed writer;
  * `run_script` — the WSL capability probe, run as a script file through the kit (the kit refuses
    `python -c` by construction, which is the point);
  * `ledger_record` — the outcome, so the chain carries it.

The WSL measurement itself is one kit-dispatched script that shells into the distro. That keeps a
single origin for every byte.

    python probes/nvbridge_build.py
    python probes/nvbridge_build.py --check
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

PROJECT = OWN / "projects" / "nvbridge"
SCHEMA = "popit.nvbridge-build/1"

# The capability probe runs *inside* Debian, driven by the kit as a script file. It answers the one
# question the project rests on: can a Linux Vulkan renderer reach this GPU through WSL at all.
WSL_PROBE = r'''#!/usr/bin/env bash
# What can this WSL2 Debian reach of the physical GPU? One measurement per line, no assumptions.
set -u
echo "os:$(. /etc/os-release 2>/dev/null; echo "$PRETTY_NAME")"
echo "kernel:$(uname -r)"
echo "virt:$(systemd-detect-virt 2>/dev/null || echo none)"
echo "dxg:$([ -e /dev/dxg ] && echo present || echo absent)"
echo "d3d12:$([ -e /usr/lib/wsl/lib/libd3d12.so ] && echo present || echo absent)"
echo "dxcore:$([ -e /usr/lib/wsl/lib/libdxcore.so ] && echo present || echo absent)"
echo "cuda:$([ -e /usr/lib/wsl/lib/libcuda.so.1 ] && echo present || echo absent)"
echo "gpu:$(/usr/lib/wsl/lib/nvidia-smi --query-gpu=name,driver_version,compute_cap --format=csv,noheader 2>/dev/null | head -1)"
echo "nvidia_icd:$([ -e /usr/share/vulkan/icd.d/nvidia_icd.json ] && echo present || echo absent)"
echo "dzn:$([ -e /usr/lib/x86_64-linux-gnu/libvulkan_dzn.so ] && echo present || echo absent)"
echo "mesa:$(dpkg-query -W -f='${Version}' mesa-vulkan-drivers:amd64 2>/dev/null | head -1)"
echo "lavapipe:$([ -e /usr/lib/x86_64-linux-gnu/libvulkan_lvp.so ] && echo present || echo absent)"
echo "directx_headers:$(apt-cache policy directx-headers-dev 2>/dev/null | grep -m1 Candidate | tr -s ' ')"
echo "cpus:$(nproc)"
echo "deadlock:$([ -d /mnt/d/SteamLibrary/steamapps/common/Deadlock ] && echo present || echo absent)"
echo "dl_vulkan_dll:$([ -e /mnt/d/SteamLibrary/steamapps/common/Deadlock/game/bin/win64/rendersystemvulkan.dll ] && echo present || echo absent)"
echo "dl_vulkan_shaders:$([ -e /mnt/d/SteamLibrary/steamapps/common/Deadlock/game/citadel/shaders_vulkan_dir.vpk ] && echo present || echo absent)"
'''

WRAPPER = '''"""Run the capability probe inside the Debian WSL distro.

This is a kit-dispatched script: `Dispatch._run_script` invokes it as a file, and it in turn carries
the probe into WSL. Keeping the WSL call in one place means the measurement has a single origin and
the kit's receipt names it.

    python probes/wsl_probe.py
"""
from __future__ import annotations

import json
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
SCRIPT = HERE / "wsl_capability.sh"
DISTRO = "Debian"


def main() -> int:
    script = SCRIPT.read_text(encoding="utf-8")
    done = subprocess.run(["wsl", "-d", DISTRO, "--", "bash", "-s"],
                          input=script.encode("utf-8"), capture_output=True, timeout=180)
    text = (done.stdout or b"").decode("utf-8", errors="replace")
    rows = {}
    for line in text.splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            rows[key.strip()] = value.strip()
    out = {
        "schema": "nvbridge.wsl-probe/1",
        "distro": DISTRO,
        "exit": done.returncode,
        "rows": rows,
        "stderr": (done.stderr or b"").decode("utf-8", errors="replace")[-600:],
    }
    target = HERE.parent / "reports" / "wsl-probe.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(out, indent=2) + "\\n", encoding="utf-8")
    for key, value in rows.items():
        print(f"  {key:18s} {value}")
    print(f"  receipt: {target}")
    return 0 if done.returncode == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
'''


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="report state without writing")
    args = parser.parse_args(argv[1:])

    ledger = Ledger(OWN)
    dispatch = Dispatch(OWN, ledger)
    base = PROJECT.relative_to(OWN).as_posix()
    written = []

    if args.check:
        report = {"schema": SCHEMA, "project": base,
                  "exists": PROJECT.is_dir(),
                  "files": sorted(p.relative_to(OWN).as_posix() for p in PROJECT.rglob("*")
                                  if p.is_file()) if PROJECT.is_dir() else []}
        print(json.dumps(report, indent=2)[:1200])
        return 0

    for name, content in (
        ("probes/wsl_capability.sh", WSL_PROBE),
        ("probes/wsl_probe.py", WRAPPER),
    ):
        result = dispatch.call("write_file", {"path": f"{base}/{name}", "content": content})
        written.append({"path": result.get("path"), "bytes": result.get("bytes")})

    run = dispatch.call("run_script", {"path": f"{base}/probes/wsl_probe.py"})
    probe = {}
    probe_path = PROJECT / "reports" / "wsl-probe.json"
    if probe_path.is_file():
        probe = json.loads(probe_path.read_text(encoding="utf-8"))

    rows = probe.get("rows") or {}
    findings = [
        {"finding": "the GPU is reachable as D3D12 and CUDA, never as an NVIDIA Vulkan ICD",
         "supported": (rows.get("dxg") == "present" and rows.get("d3d12") == "present"
                       and rows.get("cuda") == "present"
                       and rows.get("nvidia_icd") == "absent"),
         "rests_on": {key: rows.get(key) for key in ("dxg", "d3d12", "cuda", "nvidia_icd")},
         "plain": ("WSL2 exposes the host GPU only as a paravirtual D3D12/DXCore device plus CUDA. "
                   "NVIDIA publishes no Vulkan ICD for WSL, so Vulkan cannot be reached through the "
                   "NVIDIA driver inside the distro at all.")},
        {"finding": "Vulkan-on-D3D12 (Mesa Dzn) is the only route, and Debian does not ship it",
         "supported": rows.get("d3d12") == "present" and rows.get("dzn") == "absent",
         "rests_on": {key: rows.get(key) for key in ("d3d12", "dzn", "mesa")},
         "plain": ("Dzn translates Vulkan to D3D12, which is what this WSL actually has. Debian 13's "
                   "Mesa 25 does not build the Dzn driver, so it must be built from source before any "
                   "Linux Vulkan renderer can touch this GPU.")},
        {"finding": "Deadlock ships a native Vulkan renderer and its shaders",
         "supported": (rows.get("dl_vulkan_dll") == "present"
                       and rows.get("dl_vulkan_shaders") == "present"),
         "rests_on": {key: rows.get(key) for key in ("dl_vulkan_dll", "dl_vulkan_shaders")},
         "plain": ("game/bin/win64/rendersystemvulkan.dll and game/citadel/shaders_vulkan*.vpk are "
                   "present, so the renderer has a real consumer rather than an imagined one.")},
        {"finding": "nvdriver cannot bind inside WSL2 and is used here as knowledge, not as a module",
         "supported": "WSL2" in str(rows.get("kernel")),
         "rests_on": {"kernel": rows.get("kernel"), "virt": rows.get("virt")},
         "plain": ("nvdriver builds nvidia_rs.ko against Linux kernel headers and binds the GPU on a "
                   "PCI bus. WSL2 runs a Microsoft kernel with no PCI access to the host GPU, so it "
                   "cannot bind. Its value is the reverse-engineered hardware knowledge it documents.")},
    ]

    report = {"schema": SCHEMA, "project": base, "written": written,
              "probe_exit": run.get("exit"), "rows": rows, "findings": findings,
              "supported": sum(1 for f in findings if f["supported"]), "total": len(findings)}
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})
    dispatch.call("write_file", {"path": f"{base}/reports/capability.json",
                                 "content": json.dumps(report, indent=2) + "\n"})
    ledger.record("act", code="nvbridge-capability", probe_exit=run.get("exit"),
                  supported=report["supported"], total=report["total"],
                  digest=report["digest"])

    print(f"  project: {PROJECT}")
    print(f"  kit-dispatched writes: {len(written)}")
    print(f"  probe exit: {run.get('exit')}")
    print(f"  findings: {report['supported']}/{report['total']} supported")
    for finding in findings:
        print(f"  {'HELD' if finding['supported'] else 'REFUSED'}  {finding['finding']}")
    print(f"  digest: {report['digest']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
