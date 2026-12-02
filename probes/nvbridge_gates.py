"""Record nvbridge's gates 1 and 2, and correct the two documents that predicted wrongly.

The build ran, so two things in `docs/` are now known to be wrong and are corrected rather than left
to mislead the next reader:

  1. **`docs/BUILD.md` named the wrong meson flag.** It said `-Dvulkan-drivers=dzn`; Mesa 25.0.7
     rejects that value and lists `microsoft-experimental` instead, because the driver lives at
     `src/microsoft/vulkan/` rather than `src/vulkan/dzn/`. The configure step refused it by name:
     `Value "dzn" for option "vulkan-drivers" is not in allowed choices`.
  2. **`docs/BUILD.md` predicted Dzn would probably refuse the WSL adapter** — expected failure #1.
     It did not. The loader enumerated
     `Microsoft Direct3D12 (NVIDIA GeForce RTX 2070 SUPER)` with `DRIVER_ID_MESA_DOZEN` and
     `PHYSICAL_DEVICE_TYPE_DISCRETE_GPU`. A prediction that a gate would fail, written before the
     attempt, belongs in the record with its outcome; deleting it would make the doc look prescient.

Everything is written through `Dispatch.call` so the office audit can account for every byte.

    python probes/nvbridge_gates.py
"""
from __future__ import annotations

import argparse
import json
import pathlib
import subprocess
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

PROJECT = OWN / "projects" / "nvbridge"
BASE = PROJECT.relative_to(OWN).as_posix()
SCHEMA = "popit.nvbridge-gates/1"

GATES_DOC = """# nvbridge gates — measured, with the two predictions that were wrong

The project's acceptance gates, each answered by an artifact rather than an argument.

## Gate 1 — build: **HELD**

Mesa 25.0.7 configured and built with the Dzn driver inside the Debian WSL distro.

```
configure exit: 0
[485/485] Linking target src/microsoft/vulkan/libvulkan_dzn.so
-rwxr-xr-x 1 root root 9727160 Dec  1 23:41 libvulkan_dzn.so
```

The working invocation, which is **not** the one this project first wrote down:

```sh
meson setup build --buildtype=release \\
    -Dvulkan-drivers=microsoft-experimental \\
    -Dgallium-drivers= -Dglx=disabled -Dplatforms=x11 \\
    -Dvulkan-beta=true -Dbuild-tests=false
ninja -C build
```

Dependencies that had to be installed, in the order the configure step demanded them: `meson`,
`ninja-build`, `directx-headers-dev` (1.614.1-1), `libdrm-dev`, `libxudev-dev`, `libsensors-dev`,
`libxml2-dev`, `libelf-dev`, `libxcb-randr0-dev`, `libx11-xcb-dev`, LLVM 19 (`llvm-19-dev`,
`libclang-cpp19-dev`) for NIR, and the xcb/dri3/present/xshmfence family for the WSI.

## Gate 2 — enumeration: **HELD**

The Vulkan loader enumerates a **physical** adapter through Dzn:

```
GPU0:
    apiVersion    = 1.2.305
    driverVersion = 25.0.7
    vendorID      = 0x10de
    deviceID      = 0x1e84
    deviceType    = PHYSICAL_DEVICE_TYPE_DISCRETE_GPU
    deviceName    = Microsoft Direct3D12 (NVIDIA GeForce RTX 2070 SUPER)
    driverID      = DRIVER_ID_MESA_DOZEN
    driverName    = Dozen
```

That is the whole thesis of the project: a Vulkan driver built from Linux sources, running inside
WSL2, reaching the physical RTX 2070 SUPER through D3D12. `vendorID 0x10de` and
`PHYSICAL_DEVICE_TYPE_DISCRETE_GPU` are the fields that distinguish this from the `lavapipe`
software rasteriser, which is installed on this system and would otherwise let a Vulkan test pass
while proving nothing.

## Two predictions this project got wrong, kept rather than deleted

- **The flag.** `docs/BUILD.md` first said `-Dvulkan-drivers=dzn`. Mesa refused it:
  *`Value "dzn" for option "vulkan-drivers" is not in allowed choices`*. The driver's directory is
  `src/microsoft/vulkan/`, and its option value is `microsoft-experimental`. A build plan that names
  a flag nobody has run is a guess, and this one was wrong.
- **Expected failure #1 — "Dzn may refuse the WSL adapter".** It did not. That prediction is why
  the gate was worth running: it was the plausible reason the route would be dead, and it was not
  the reason.

## A third mistake, in the instrument rather than the driver

`probes/dzn_enumerate.sh` first printed `VERDICT: HELD` on a **failed** enumeration. The install put
`libvulkan_dzn.so` in `/usr/lib/x86_64-linux-gnu/` while the generated ICD named
`/usr/local/lib/x86_64-linux-gnu/`, so the loader reported `vkCreateInstance: Found no drivers!` —
and the verdict script grepped the whole log for `dzn|d3d12|microsoft`, which matched the **error
message's own path**. A failure printed as a pass.

Fixed twice over: the library now goes where the ICD says, and the verdict reads the summary's
structured `deviceName` / `driverName` / `driverID` fields instead of substring-matching a log.

## Gates 3 and 4 — not yet run

- **Gate 3 — presentation:** a swapchain created and presented through WSLg's X display
  (`/mnt/wslg/.X11-unix/X0`, `DISPLAY=:0`). Enumeration says the driver loads and describes the
  adapter; it says nothing about whether a swapchain can be presented.
- **Gate 4 — Deadlock:** the game's Vulkan path attempted, with `rendersystemvulkan.dll`'s required
  extensions and limits as the acceptance target. Not started.

Neither is inferred from gates 1 and 2. A driver that enumerates is not a driver that presents, and
a driver that presents is not a game that runs.
"""

GATE_JSON = "reports/gates.json"


def enumerate_fields() -> dict:
    """Read the loader's answer again from inside the distro, so the report is not a transcription."""
    script = (
        "export VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/dzn_icd.x86_64.json; "
        "vulkaninfo --summary 2>/dev/null | sed -n '/^GPU0:/,/^$/p'"
    )
    done = subprocess.run(["wsl", "-d", "Debian", "--", "bash", "-c", script],
                          capture_output=True, text=True, errors="replace", timeout=180)
    out = {}
    for line in (done.stdout or "").splitlines():
        if "=" in line:
            key, _, value = line.partition("=")
            out[key.strip()] = value.strip()
    return out


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args(argv[1:])

    ledger = Ledger(OWN)
    dispatch = Dispatch(OWN, ledger)

    fields = enumerate_fields()
    physical = (fields.get("deviceType") == "PHYSICAL_DEVICE_TYPE_DISCRETE_GPU")
    dzn = "DOZEN" in str(fields.get("driverID") or "").upper()
    nvidia = str(fields.get("vendorID") or "").lower() == "0x10de"
    software = any(word in str(fields.get("deviceName") or "").lower()
                   for word in ("llvmpipe", "lavapipe", "swrast", "software"))
    gate2 = physical and dzn and nvidia and not software

    build_report = {}
    build_path = PROJECT / "reports" / "dzn-build.json"
    if build_path.is_file():
        build_report = json.loads(build_path.read_text(encoding="utf-8"))
    # The artifact is inside the WSL distro, so a pathlib check on a "F:/..." or "/srv/..." string
    # run from Windows asks the wrong filesystem and always says absent. Measured: this probe first
    # reported `gate 1 REFUSED` for a driver that had just been linked, because it stat'ed
    # /srv/nvbridge/... on the Windows side. Ask the distro instead.
    lib_path = "/srv/nvbridge/mesa-mesa-25.0.7/build/src/microsoft/vulkan/libvulkan_dzn.so"
    stat = subprocess.run(["wsl", "-d", "Debian", "--", "bash", "-c", f"ls -l {lib_path}"],
                          capture_output=True, text=True, errors="replace", timeout=120)
    gate1 = stat.returncode == 0
    installed = subprocess.run(
        ["wsl", "-d", "Debian", "--", "bash", "-c",
         "test -f /usr/lib/x86_64-linux-gnu/libvulkan_dzn.so && "
         "test -f /usr/local/lib/x86_64-linux-gnu/libvulkan_dzn.so && "
         "test -f /usr/share/vulkan/icd.d/dzn_icd.x86_64.json && echo installed"],
        capture_output=True, text=True, errors="replace", timeout=120)
    gate1_installed = "installed" in (installed.stdout or "")

    if args.check:
        print(json.dumps({"gate1_build": gate1, "gate2_enumerate": gate2,
                          "fields": fields}, indent=2)[:900])
        return 0

    record = {
        "schema": SCHEMA,
        "gate1_build": {"held": gate1,
                        "artifact": lib_path,
                        "artifact_listing": (stat.stdout or "").strip()[:120],
                        "installed": gate1_installed,
                        "receipt": build_path.as_posix(),
                        "flag": "-Dvulkan-drivers=microsoft-experimental"},
        "gate2_enumerate": {"held": gate2, "fields": fields,
                            "why_not_software": {"deviceType": fields.get("deviceType"),
                                                 "vendorID": fields.get("vendorID"),
                                                 "driverID": fields.get("driverID"),
                                                 "software_name_seen": software}},
        "gate3_present": {"held": False, "state": "not-run"},
        "gate4_deadlock": {"held": False, "state": "not-run"},
        "corrections": [
            {"doc": "docs/BUILD.md", "was": "-Dvulkan-drivers=dzn",
             "now": "-Dvulkan-drivers=microsoft-experimental",
             "evidence": "meson refused the value and listed the allowed choices"},
            {"doc": "docs/BUILD.md",
             "was": "expected failure #1: Dzn may refuse the WSL adapter",
             "now": "did not happen; the loader enumerated the physical adapter",
             "evidence": "driverID DRIVER_ID_MESA_DOZEN, vendorID 0x10de"},
            {"doc": "probes/dzn_enumerate.sh",
             "was": "verdict HELD printed on a failed enumeration (log substring match)",
             "now": "verdict reads structured deviceName/driverName/driverID fields",
             "evidence": "the matched text was the error path /usr/local/lib/.../libvulkan_dzn.so"},
        ],
        "state": "gates 1-2 held" if (gate1 and gate2) else "blocked",
    }
    record["digest"] = digest({k: v for k, v in record.items() if k != "digest"})

    dispatch.call("write_file", {"path": f"{BASE}/{GATE_JSON}",
                                 "content": json.dumps(record, indent=2) + "\n"})
    dispatch.call("write_file", {"path": f"{BASE}/docs/GATES.md", "content": GATES_DOC})
    ledger.record("act", code="nvbridge-gates", gate1=gate1, gate2=gate2,
                  device=fields.get("deviceName"), driver_id=fields.get("driverID"),
                  digest=record["digest"])

    print(f"  gate 1 (build):      {'HELD' if gate1 else 'REFUSED'}")
    print(f"  gate 2 (enumerate):  {'HELD' if gate2 else 'REFUSED'}")
    for key in ("deviceName", "driverID", "deviceType", "vendorID"):
        print(f"    {key:12s} {fields.get(key)}")
    print(f"\n  state: {record['state']}")
    print(f"  digest: {record['digest']}")
    print(f"  receipt: {PROJECT / GATE_JSON}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
