"""Gate 4, step 1: what does Deadlock's Vulkan renderer actually require?

Gate 4 in the ticket is "the game's Vulkan path attempted, with `rendersystemvulkan.dll`'s required
extensions and limits as the acceptance target". Before attempting anything, this reads the DLL's own
import table: which Vulkan entry points it links against tells you which generations of the API and
which optional extensions it depends on. That is a measurement of the target, and it replaces the
guess the ticket would otherwise carry.

It also settles an architectural question that has to be answered before gate 4 means anything:

    `rendersystemvulkan.dll` is a Windows PE loaded by `deadlock.exe` through Windows' vulkan-1.dll.
    Dzn is a Linux `.so` that the *Linux* Vulkan loader loads inside WSL. A Linux ICD cannot serve a
    Windows process, so "Dzn renders Deadlock" cannot mean "the Windows .exe loads the WSL driver".

The only route that connects them is a Windows compatibility layer inside WSL (Wine/Proton), where
Wine is the Win32 host and Dzn is the Vulkan driver below it. This step measures the DLL so that
route can be judged on its requirements rather than on enthusiasm.

    python probes/deadlock_vulkan_imports.py
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import struct
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
PROJECT = OWN / "projects" / "nvbridge"
BASE = PROJECT.relative_to(OWN).as_posix()
SCHEMA = "nvbridge.deadlock-vulkan-imports/1"
DLL = pathlib.Path(r"D:/SteamLibrary/steamapps/common/Deadlock/game/bin/win64/"
                   r"rendersystemvulkan.dll")

# Vulkan entry points whose presence in the import table says something specific about the target.
SIGNALS = {
    "vkCreateInstance": "uses the Vulkan instance path at all",
    "vkCreateDevice": "creates a logical device",
    "vkCreateSwapchainKHR": "uses the swapchain extension (Wine must provide it)",
    "vkGetPhysicalDeviceFeatures2": "queries features through the KHR/1.1 struct chain",
    "vkGetPhysicalDeviceProperties2": "queries properties through the struct chain",
    "vkGetPhysicalDeviceMemoryProperties2": "1.1 memory properties",
    "vkGetPhysicalDeviceQueueFamilyProperties2": "1.1 queue properties",
    "vkGetSemaphoreCounterValue": "Vulkan 1.2 timeline semaphores",
    "vkWaitSemaphores": "Vulkan 1.2 timeline semaphores",
    "vkGetBufferDeviceAddress": "Vulkan 1.2 buffer device address",
    "vkCmdDrawIndirectCount": "Vulkan 1.2 draw indirect count",
    "vkGetPhysicalDeviceToolProperties": "Vulkan 1.3 tool properties",
    "vkCmdPipelineBarrier2": "Vulkan 1.3 synchronization2",
    "vkQueueSubmit2": "Vulkan 1.3 synchronization2",
    "vkCmdBeginRendering": "Vulkan 1.3 dynamic rendering",
    "vkCreateDescriptorUpdateTemplate": "descriptor update templates",
    "vkGetMemoryFdKHR": "external memory (Linux fd path)",
    "vkGetMemoryWin32HandleKHR": "external memory (Windows handle path)",
    "vkGetPhysicalDeviceSurfaceCapabilities2KHR": "surface capabilities 2",
    "vkSetDebugUtilsObjectNameEXT": "debug utils naming",
    "vkCreateShaderModule": "SPIR-V shader modules",
    "vkCreateRayTracingPipelinesKHR": "ray tracing",
    "vkCmdTraceRaysKHR": "ray tracing dispatch",
    "vkGetAccelerationStructureBuildSizesKHR": "acceleration structures",
}


def read_imported_names(path: pathlib.Path) -> set[str]:
    """Every ASCII string in the binary that looks like a Vulkan entry point.

    A full PE import-table walk would be more precise about *which* library exports each name. This
    reads the names, which is enough to answer "what API surface does this DLL touch", and it says so
    rather than implying an import-table parse it did not do.
    """
    data = path.read_bytes()
    names: set[str] = set()
    for match in re.finditer(rb"vk[A-Z][A-Za-z0-9_]{3,60}", data):
        try:
            names.add(match.group(0).decode("ascii"))
        except UnicodeDecodeError:
            continue
    return names


def pe_metadata(path: pathlib.Path) -> dict:
    """Machine, size and timestamp from the PE header, so the target is pinned to a build."""
    data = path.read_bytes()
    if data[:2] != b"MZ":
        return {"error": "not a PE"}
    offset = struct.unpack_from("<I", data, 0x3C)[0]
    if data[offset:offset + 4] != b"PE\0\0":
        return {"error": "no PE signature"}
    machine = struct.unpack_from("<H", data, offset + 4)[0]
    sections = struct.unpack_from("<H", data, offset + 6)[0]
    stamp = struct.unpack_from("<I", data, offset + 8)[0]
    magic = struct.unpack_from("<H", data, offset + 24)[0]
    return {"machine": hex(machine),
            "machine_name": {0x8664: "x86-64", 0x14c: "x86"}.get(machine, "other"),
            "sections": sections, "timestamp": stamp,
            "pe32_plus": magic == 0x20B, "bytes": len(data)}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args(argv[1:])

    if not DLL.is_file():
        report = {"schema": SCHEMA, "refused": "deadlock-vulkan-dll-absent", "path": str(DLL)}
        print(json.dumps(report, indent=2))
        return 2

    meta = pe_metadata(DLL)
    names = read_imported_names(DLL)
    signals = {name: SIGNALS[name] for name in sorted(names) if name in SIGNALS}

    # Group by the API generation the names imply, which is what a compatibility layer has to supply.
    generations = {
        "vulkan-1.0-core": bool(signals.get("vkCreateInstance") and signals.get("vkCreateDevice")),
        "vulkan-1.1-struct-chain": any(key in signals for key in
                                       ("vkGetPhysicalDeviceFeatures2",
                                        "vkGetPhysicalDeviceProperties2")),
        "vulkan-1.2-timeline-or-bda": any(key in signals for key in
                                          ("vkWaitSemaphores", "vkGetBufferDeviceAddress",
                                           "vkCmdDrawIndirectCount")),
        "vulkan-1.3-dynamic-rendering": any(key in signals for key in
                                            ("vkCmdBeginRendering", "vkQueueSubmit2",
                                             "vkCmdPipelineBarrier2")),
        "swapchain-khr": "vkCreateSwapchainKHR" in signals,
        "ray-tracing": any("RayTracing" in name or "TraceRays" in name or
                           "AccelerationStructure" in name for name in names),
        "windows-external-memory": "vkGetMemoryWin32HandleKHR" in signals,
    }

    report = {
        "schema": SCHEMA,
        "dll": {"path": str(DLL), **meta},
        "vulkan_names_found": len([n for n in names if n.startswith("vk")]),
        "signals": signals,
        "generations": generations,
        "architecture_note": (
            "rendersystemvulkan.dll is a Windows PE. Dzn is a Linux .so loaded by the Linux Vulkan "
            "loader inside WSL. A Linux ICD cannot serve a Windows process, so gate 4 cannot mean "
            "'deadlock.exe loads the WSL driver'. The routes that can connect them are: (a) run the "
            "Windows binary under Wine/Proton inside WSL, where Wine is the Win32 host and Dzn is the "
            "Vulkan driver underneath; or (b) a Windows-side Vulkan ICD, which is not what this "
            "project built."),
        "how_names_were_read": (
            "ASCII scan for vk* symbols across the whole binary, not a PE import-table walk. It "
            "answers 'which entry points does this DLL reference', not 'which library exports each'."),
        "gate4_state": "requirements measured; no attempt run",
    }

    if args.check:
        print(json.dumps({"signals": len(signals), "generations": generations}, indent=2))
        return 0

    sys.path.insert(0, str(OWN))
    from devkit.dispatch import Dispatch  # noqa: E402
    from devkit.ledger import Ledger, digest  # noqa: E402

    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})
    ledger = Ledger(OWN)
    dispatch = Dispatch(OWN, ledger)
    dispatch.call("write_file", {"path": f"{BASE}/reports/gate4-requirements.json",
                                 "content": json.dumps(report, indent=2) + "\n"})
    ledger.record("act", code="nvbridge-gate4-requirements", signals=len(signals),
                  dll_bytes=meta.get("bytes"), digest=report["digest"])

    print(f"  DLL: {DLL.name}  {meta.get('machine_name')}  {meta.get('bytes')} bytes")
    print(f"  vk* names referenced: {report['vulkan_names_found']}")
    print(f"  recognised entry points: {len(signals)}")
    for name, why in signals.items():
        print(f"    {name:38s} {why}")
    print("\n  API generations this renderer touches:")
    for name, used in generations.items():
        print(f"    {'YES' if used else '-  '}  {name}")
    print(f"\n  digest: {report['digest']}")
    print(f"  receipt: {PROJECT / 'reports/gate4-requirements.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
