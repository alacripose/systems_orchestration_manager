"""Correct docs/BUILD.md now that the build has actually run.

The build plan was written before the build, and two of its claims turned out wrong. Leaving them
would mislead the next reader, and deleting them would make the doc look prescient. So this rewrites
the plan to what was measured, keeps a section naming what was wrong, and points at
`docs/GATES.md` and `reports/gates.json` for the evidence.

    python probes/nvbridge_build_doc.py
"""
from __future__ import annotations

import argparse
import pathlib
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger  # noqa: E402

PROJECT = OWN / "projects" / "nvbridge"
BASE = PROJECT.relative_to(OWN).as_posix()

BUILD = """# Building Mesa Dzn inside the Debian WSL distro

**This plan has been run.** It is not a prediction any more: the driver builds and the loader
enumerates the physical GPU. Evidence is `reports/gates.json` and `docs/GATES.md`; the raw loader
answer is reproduced at the end.

## What actually worked

```sh
sudo apt-get install -y build-essential meson ninja-build pkg-config git \\
    python3-mako python3-yaml python3-packaging directx-headers-dev libvulkan-dev \\
    libdrm-dev libudev-dev libsensors-dev libxml2-dev libelf-dev \\
    libxcb-randr0-dev libx11-xcb-dev libxcb-dri3-dev libxcb-present-dev \\
    libxshmfence-dev libxcb-xfixes0-dev libxcb-glx0-dev \\
    llvm-19-dev libclang-cpp19-dev clang-19

curl -sSL -o mesa.tar.gz \\
    https://gitlab.freedesktop.org/mesa/mesa/-/archive/mesa-25.0.7/mesa-mesa-25.0.7.tar.gz
tar -xzf mesa.tar.gz -C /srv/nvbridge && cd /srv/nvbridge/mesa-mesa-25.0.7

meson setup build --buildtype=release \\
    -Dvulkan-drivers=microsoft-experimental \\
    -Dgallium-drivers= -Dglx=disabled -Dplatforms=x11 \\
    -Dvulkan-beta=true -Dbuild-tests=false
ninja -C build
```

The result, in the build log's own words:

```
[485/485] Linking target src/microsoft/vulkan/libvulkan_dzn.so
```

## Install where the ICD says, not where is conventional

This is the step that produced the project's most instructive failure. The generated
`dzn_icd.x86_64.json` names:

```json
{"ICD": {"api_version": "1.1.305",
         "library_path": "/usr/local/lib/x86_64-linux-gnu/libvulkan_dzn.so"}}
```

Copying the `.so` to `/usr/lib/x86_64-linux-gnu/` instead is the obvious move and it is wrong: the
loader cannot open the library its JSON names and reports
`vkCreateInstance: Found no drivers!` while the driver sits right there, built and correct.

```sh
sudo mkdir -p /usr/local/lib/x86_64-linux-gnu
sudo cp build/src/microsoft/vulkan/libvulkan_dzn.so /usr/local/lib/x86_64-linux-gnu/
sudo cp build/src/microsoft/vulkan/dzn_icd.x86_64.json \\
    /usr/share/vulkan/icd.d/dzn_icd.x86_64.json
VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/dzn_icd.x86_64.json vulkaninfo --summary
```

## Verify the right thing

`lavapipe` is installed on this system (`libvulkan_lvp.so`), so a Vulkan test can pass on Mesa's
software rasteriser and prove nothing about the GPU. The fields that distinguish the real answer:

```
deviceName = Microsoft Direct3D12 (NVIDIA GeForce RTX 2070 SUPER)
driverID   = DRIVER_ID_MESA_DOZEN
deviceType = PHYSICAL_DEVICE_TYPE_DISCRETE_GPU
vendorID   = 0x10de
```

A verdict that greps the log for `dzn` is not enough — the loader's own **error** messages name the
driver's path, so a substring match fires on failure. Read the summary's structured fields.

## What this plan got wrong, kept rather than deleted

| claim, written before the build | what happened |
|---|---|
| `-Dvulkan-drivers=dzn` | **wrong.** Mesa 25.0.7 lists `microsoft-experimental`; the driver lives at `src/microsoft/vulkan/`, not `src/vulkan/dzn/`. Configure refused the value by name. |
| Expected failure #1: "Dzn may refuse the WSL adapter" | **did not happen.** The adapter enumerated with `PHYSICAL_DEVICE_TYPE_DISCRETE_GPU`. |
| Expected failure #2: "WSLg's X server may not accept a D3D12-backed swapchain" | **not yet tested.** That is gate 3, and enumeration says nothing about presentation. |
| Expected failure #3: "Deadlock's feature requirements may exceed what Dzn implements" | **not yet tested.** That is gate 4. |

A blocked route reported with its error is a completed experiment. So is a route that opened, if the
thing that opened is named precisely: **gates 1 and 2 held; gates 3 and 4 have not been run**, and a
driver that enumerates a device is not yet a renderer.
"""


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args(argv[1:])

    if args.check:
        path = PROJECT / "docs" / "BUILD.md"
        text = path.read_text(encoding="utf-8") if path.is_file() else ""
        print(f"  has microsoft-experimental: {'microsoft-experimental' in text}")
        print(f"  still says -Dvulkan-drivers=dzn: {'-Dvulkan-drivers=dzn\\n' in text}")
        return 0

    ledger = Ledger(OWN)
    dispatch = Dispatch(OWN, ledger)
    result = dispatch.call("write_file", {"path": f"{BASE}/docs/BUILD.md", "content": BUILD})
    ledger.record("act", code="nvbridge-build-doc", bytes=result.get("bytes"),
                  corrected=["vulkan-drivers flag", "install path"])
    print(f"  docs/BUILD.md corrected: {result.get('bytes')} bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
