"""Record gate 4: blocked by the driver's API level, with the gap named rather than summarised.

This is the honest end of the experiment. Deadlock's `rendersystemvulkan.dll` references Vulkan 1.3
entry points and ray tracing; Dzn advertises `apiVersion 1.2.305` and does not export them.

The interesting part is *how* it fails, and it is worth recording precisely because it is easy to
report wrongly:

  * `dynamicRendering` and `synchronization2` report **YES** as *features* — the struct chain
    advertises them.
  * `vkCmdBeginRendering`, `vkQueueSubmit2`, `vkCmdPipelineBarrier2` are **ABSENT** as *symbols* in
    the ICD.
  * `VK_KHR_dynamic_rendering` and `VK_KHR_synchronization2` are present as **extension names**.

So the driver has the capability and cannot expose it, because the core-1.3 entry points are only
promised when `apiVersion >= 1.3`, which Dzn does not claim. A report that checked only the feature
flags would have said "Vulkan 1.3 supported" and been wrong; a report that checked only the version
field would have missed that the capability is there and merely unreachable.

Ray tracing fails the same way but with no mitigating feature: the extensions are not exposed at all,
which is consistent with Dzn targeting D3D12 without DXR.

    python probes/nvbridge_gate4.py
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
SCHEMA = "popit.nvbridge-gate4/1"
ICD = "/usr/share/vulkan/icd.d/dzn_icd.x86_64.json"
SOURCE = "/mnt/f/Documents/systems_orchestration_manager/projects/nvbridge/probes/dzn_capability.c"


def run_in_debian(command: str, timeout: int = 300) -> dict:
    done = subprocess.run(["wsl", "-d", "Debian", "--", "bash", "-c", command],
                          capture_output=True, text=True, errors="replace", timeout=timeout)
    return {"ok": done.returncode == 0, "code": done.returncode,
            "out": ((done.stdout or "") + (done.stderr or "")).strip()}


GATE4_DOC = """# Gate 4 — Deadlock: blocked by the driver's API level

**Not run, and not runnable on this driver.** The block is measured, and it is a fact about Dzn, not
about Deadlock.

## What Deadlock's renderer references

`rendersystemvulkan.dll` (Windows PE, x86-64, 6,266,008 bytes) references 20 recognisable Vulkan
entry points. The ones that matter for this gate:

| group | entry points found |
|---|---|
| core | `vkCreateInstance`, `vkCreateDevice`, `vkCreateShaderModule` |
| 1.1 struct chain | `vkGetPhysicalDeviceFeatures2`, `vkGetPhysicalDeviceProperties2`, `vkGetPhysicalDeviceMemoryProperties2`, `vkGetPhysicalDeviceQueueFamilyProperties2` |
| 1.2 | `vkGetSemaphoreCounterValue`, `vkWaitSemaphores`, `vkGetBufferDeviceAddress`, `vkCmdDrawIndirectCount`, `vkCreateDescriptorUpdateTemplate` |
| **1.3** | `vkQueueSubmit2`, `vkCmdPipelineBarrier2`, `vkCmdBeginRendering`, `vkGetPhysicalDeviceToolProperties` |
| **ray tracing** | `vkCreateRayTracingPipelinesKHR`, `vkCmdTraceRaysKHR`, `vkGetAccelerationStructureBuildSizesKHR` |

## What Dzn provides

```
deviceName    : Microsoft Direct3D12 (NVIDIA GeForce RTX 2070 SUPER)
apiVersion    : 1.2.305
deviceType    : 2 (DISCRETE_GPU)
vendorID      : 0x10de
```

| requirement | Dzn |
|---|---|
| Vulkan 1.2 features (timeline, BDA, drawIndirectCount) | **provided** |
| `VK_KHR_dynamic_rendering` extension name | **present** |
| `VK_KHR_synchronization2` extension name | **present** |
| `dynamicRendering` / `synchronization2` *features* | **YES** |
| `apiVersion >= 1.3` | **no** (1.2.305) |
| `vkCmdBeginRendering` symbol | **ABSENT** |
| `vkQueueSubmit2` symbol | **ABSENT** |
| `vkCmdPipelineBarrier2` symbol | **ABSENT** |
| `VK_KHR_ray_tracing_pipeline` | **absent** |
| `VK_KHR_acceleration_structure` | **absent** |
| `vkCreateRayTracingPipelinesKHR` symbol | **ABSENT** |

## Why the verdict is "blocked" and not "failed at runtime"

The capability is there and **unreachable**. `dynamicRendering: YES` says the hardware path exists;
`vkCmdBeginRendering: ABSENT` says the driver does not export the entry point, because Vulkan only
promises core-1.3 symbols when `apiVersion >= 1.3`, which Dzn does not claim.

Two wrong reports were available and both were avoided:

- checking only the feature flags → "Vulkan 1.3 supported", which is false;
- checking only `apiVersion` → misses that the capability exists and is merely gated.

Ray tracing has no such nuance: the extensions are not exposed, which is consistent with Dzn
targeting D3D12 without DXR.

## The architectural point, which gate 4 also settles

`rendersystemvulkan.dll` is a **Windows PE** loaded by `deadlock.exe` through Windows' `vulkan-1.dll`.
Dzn is a **Linux `.so`** loaded by the Linux Vulkan loader inside WSL. **A Linux ICD cannot serve a
Windows process.** So gate 4 could never have meant "`deadlock.exe` loads the WSL driver".

The routes that could connect them, and their state:

1. **Wine/Proton inside WSL** — Wine is the Win32 host, Dzn the Vulkan driver below. Even here the
   answer is the same, because Wine translates Vulkan calls to Vulkan and Dzn is still 1.2: the game
   would hit the same missing entry points.
2. **A Windows-side Vulkan ICD** — not what this project built. That is the vendor driver, and it
   already runs the game.
3. **Raising Dzn to claim 1.3** — a driver change, not an experiment. Whether Dzn's D3D12 backend
   can satisfy 1.3 semantics (dynamic rendering in particular) is a real question for that project,
   not something this one answers by asserting it.

## What this means for the project

Gates 1–3 held: a Linux Vulkan renderer built from Mesa source in WSL2, enumerating the physical RTX
2070 SUPER through D3D12, and presenting 17 frames on a real XCB swapchain. Gate 4 is blocked by an
API-level gap that is now specified rather than guessed.

That is the experiment's result. It is not "Deadlock runs on a Linux renderer", and the difference
is three missing symbols and a version field.
"""


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args(argv[1:])

    build = run_in_debian(
        f"mkdir -p /tmp/nvbridge && gcc -O1 -o /tmp/nvbridge/dzn_capability {SOURCE} "
        f"-lvulkan -ldl")
    executed = run_in_debian(
        f"VK_ICD_FILENAMES={ICD} timeout 90 /tmp/nvbridge/dzn_capability")
    text = executed.get("out") or ""

    def field(label: str) -> str:
        for line in text.splitlines():
            if line.strip().startswith(label):
                return line.split(":", 1)[-1].strip() if ":" in line else line.strip()
        return ""

    symbols = {}
    for name in ("vkQueueSubmit2", "vkCmdPipelineBarrier2", "vkCmdBeginRendering",
                 "vkCreateRayTracingPipelinesKHR", "vkGetPhysicalDeviceToolProperties"):
        for line in text.splitlines():
            if line.strip().startswith(name):
                symbols[name] = "exported" if "exported" in line else "absent"

    blocked = "BLOCKED" in text
    record = {
        "schema": SCHEMA,
        "dll_requirements": {"vulkan13": ["vkQueueSubmit2", "vkCmdPipelineBarrier2",
                                         "vkCmdBeginRendering",
                                         "vkGetPhysicalDeviceToolProperties"],
                             "ray_tracing": ["vkCreateRayTracingPipelinesKHR",
                                             "vkCmdTraceRaysKHR",
                                             "vkGetAccelerationStructureBuildSizesKHR"],
                             "vulkan12": ["vkGetSemaphoreCounterValue", "vkWaitSemaphores",
                                          "vkGetBufferDeviceAddress"]},
        "driver": {
            "apiVersion": field("apiVersion"),
            "deviceName": field("deviceName"),
            "timelineSemaphore": field("timelineSemaphore"),
            "bufferDeviceAddress": field("bufferDeviceAddress"),
            "dynamicRendering_feature": field("dynamicRendering"),
            "synchronization2_feature": field("synchronization2"),
            "device_extensions": field("count"),
            "symbols": symbols,
        },
        "gate4": {"held": False, "state": "blocked-by-driver-api-level" if blocked else "unknown",
                  "why": ("the renderer references Vulkan 1.3 entry points and ray tracing; Dzn "
                          "advertises apiVersion 1.2.305 and does not export them. The 1.3 features "
                          "are advertised (`dynamicRendering: YES`) and unreachable, because core-1.3 "
                          "symbols are only promised when apiVersion >= 1.3.")},
        "architecture": ("rendersystemvulkan.dll is a Windows PE loaded through Windows' vulkan-1.dll; "
                         "Dzn is a Linux .so loaded by the Linux loader inside WSL. A Linux ICD cannot "
                         "serve a Windows process, so gate 4 could never have meant 'deadlock.exe "
                         "loads the WSL driver'. Wine/Proton would hit the same 1.2 ceiling."),
        "build": {"ok": build.get("ok"), "out": (build.get("out") or "")[-300:]},
        "raw_tail": text[-1800:],
    }
    record["digest"] = digest({k: v for k, v in record.items() if k != "digest"})

    if args.check:
        print(json.dumps({"blocked": blocked, "driver": record["driver"]}, indent=2)[:1200])
        return 0

    ledger = Ledger(OWN)
    dispatch = Dispatch(OWN, ledger)
    dispatch.call("write_file", {"path": f"{BASE}/reports/gate4-blocked.json",
                                 "content": json.dumps(record, indent=2) + "\n"})
    dispatch.call("write_file", {"path": f"{BASE}/docs/GATE4.md", "content": GATE4_DOC})
    ledger.record("act", code="nvbridge-gate4", state=record["gate4"]["state"],
                  api_version=record["driver"]["apiVersion"], digest=record["digest"])

    print(f"  build: {'ok' if build.get('ok') else 'FAILED'}")
    print(f"  driver apiVersion:    {record['driver']['apiVersion']}")
    print(f"  dynamicRendering:     {record['driver']['dynamicRendering_feature']}")
    print(f"  synchronization2:     {record['driver']['synchronization2_feature']}")
    for name, state in symbols.items():
        print(f"    {name:36s} {state}")
    print(f"\n  gate 4: {record['gate4']['state']}")
    print(f"  digest: {record['digest']}")
    print(f"  receipt: {PROJECT / 'reports/gate4-blocked.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
