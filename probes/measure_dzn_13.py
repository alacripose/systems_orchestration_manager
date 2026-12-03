"""Measure the Dzn Vulkan 1.3 gap before trying to cross it.

nvbridge's gate 4 is blocked because *"Dzn is 1.2, the renderer references 1.3 + ray tracing"*. That sentence
has been repeated in this project for two turns and has never been measured on this machine. A blocked gate
described from memory is a claim, not a finding, so this measures each piece separately:

  1. **What version does Dzn actually report?** `vkEnumerateInstanceVersion` and the adapter's `apiVersion`.
     nvbridge measured 1.2 at some point; is it 1.2 now, and which minor exactly?
  2. **What does an instance at 1.3 do?** Creating an instance with `apiVersion = VK_API_VERSION_1_3` against
     a 1.2 driver is where a loader and driver disagree loudly or quietly. Both are useful.
  3. **Does Shokado even emit 1.3?** `skd-llc --spirv=1.N` refused `1.2` earlier with *"that environment does
     not support this SPIR-V version"*, which is a statement about the **environment**, not the version. That
     needs resolving, because if no environment supports it then the 1.3 question starts upstream of Dzn.
  4. **Which features would a 1.3 module need?** Ray tracing, timeline semaphores, dynamic rendering and
     buffer device address are the ones a modern renderer reaches for. Each can be queried.

## Why measure before changing anything

Because the failure mode this office keeps recording is trying to cross a gap that was never measured. If Dzn
reports 1.3 capability but nvbridge recorded 1.2, the block is a stale note. If Dzn truly lacks it, the answer
is not to patch Dzn: it is to say precisely which of the four features is missing, which turns a blocked gate
into a specified one.

## What this probe will not do

It will not patch Mesa, and it will not report the gap as closed because an instance at 1.3 was created. A
driver that accepts a 1.3 instance but leaves every 1.3 feature disabled has not closed the gap, it has moved
the refusal.

    python probes/measure_dzn_13.py --receipt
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

DISTRO = "Debian"
SHOKADO = "/tmp/shokado"
SKD_LLC = f"{SHOKADO}/.build/debug/bin/skd-llc"
PROBE_C = r'''#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <vulkan/vulkan.h>

/* Measure the Dzn version gap: what the loader offers, what the adapter reports, what an instance at 1.3 does,
 * and which of the four features a modern renderer reaches for are actually available.
 *
 * Every line is either "held <name> <detail>" or "refused <name> <detail>", so the receipt can be read by name
 * rather than by whichever line came last. */

static void held(const char *name, const char *detail) { printf("held %s %s\n", name, detail); }
static void refused(const char *name, const char *detail) { printf("refused %s %s\n", name, detail); }

static PFN_vkCreateInstance real_create = NULL;
static VkInstance instance = VK_NULL_HANDLE;

int main(void) {
    /* 1. What does the loader itself offer? */
    PFN_vkEnumerateInstanceVersion enumerate_version =
        (PFN_vkEnumerateInstanceVersion)vkGetInstanceProcAddr(NULL, "vkEnumerateInstanceVersion");
    if (enumerate_version) {
        uint32_t version = 0;
        if (enumerate_version(&version) == VK_SUCCESS) {
            char detail[128];
            snprintf(detail, sizeof(detail), "loader api %u.%u.%u",
                     VK_VERSION_MAJOR(version), VK_VERSION_MINOR(version), VK_VERSION_PATCH(version));
            held("loader-version", detail);
        } else {
            refused("loader-version", "vkEnumerateInstanceVersion failed");
        }
    } else {
        refused("loader-version", "vkEnumerateInstanceVersion absent (pre-1.1 loader)");
    }

    /* 2. Create an instance at 1.3 and see what happens. A driver that refuses is a clear answer. */
    VkApplicationInfo app13 = {0};
    app13.sType = VK_STRUCTURE_TYPE_APPLICATION_INFO;
    app13.pApplicationName = "measure-dzn-13";
    app13.apiVersion = VK_API_VERSION_1_3;
    VkInstanceCreateInfo ici13 = {0};
    ici13.sType = VK_STRUCTURE_TYPE_INSTANCE_CREATE_INFO;
    ici13.pApplicationInfo = &app13;
    VkResult r13 = vkCreateInstance(&ici13, NULL, &instance);
    if (r13 == VK_SUCCESS) {
        held("instance-1.3-created", "vkCreateInstance at VK_API_VERSION_1_3 returned VK_SUCCESS");
        vkDestroyInstance(instance, NULL);
        instance = VK_NULL_HANDLE;
    } else {
        char detail[128];
        snprintf(detail, sizeof(detail), "vkCreateInstance at 1.3 returned %d", (int)r13);
        refused("instance-1.3-created", detail);
    }

    /* 3. The adapter, at 1.0 so the instance always exists, then read its apiVersion. */
    VkApplicationInfo app10 = {0};
    app10.sType = VK_STRUCTURE_TYPE_APPLICATION_INFO;
    app10.pApplicationName = "measure-dzn-13";
    app10.apiVersion = VK_API_VERSION_1_0;
    VkInstanceCreateInfo ici10 = {0};
    ici10.sType = VK_STRUCTURE_TYPE_INSTANCE_CREATE_INFO;
    ici10.pApplicationInfo = &app10;
    if (vkCreateInstance(&ici10, NULL, &instance) != VK_SUCCESS) {
        refused("adapter-api", "no instance");
        return 0;
    }

    uint32_t count = 0;
    vkEnumeratePhysicalDevices(instance, &count, NULL);
    if (count == 0) { refused("adapter-api", "no physical device"); return 0; }
    VkPhysicalDevice *devices = malloc(sizeof(VkPhysicalDevice) * count);
    vkEnumeratePhysicalDevices(instance, &count, devices);

    VkPhysicalDevice dzn = VK_NULL_HANDLE;
    for (uint32_t i = 0; i < count; i++) {
        VkPhysicalDeviceProperties props;
        vkGetPhysicalDeviceProperties(devices[i], &props);
        printf("adapter %u %s api %u.%u.%u\n", i, props.deviceName,
               VK_VERSION_MAJOR(props.apiVersion), VK_VERSION_MINOR(props.apiVersion),
               VK_VERSION_PATCH(props.apiVersion));
        if (strstr(props.deviceName, "Direct3D12") || strstr(props.deviceName, "Dzn") ||
            strstr(props.deviceName, "Dozen")) {
            dzn = devices[i];
            char detail[200];
            snprintf(detail, sizeof(detail), "%s api %u.%u.%u", props.deviceName,
                     VK_VERSION_MAJOR(props.apiVersion), VK_VERSION_MINOR(props.apiVersion),
                     VK_VERSION_PATCH(props.apiVersion));
            held("dzn-adapter-api", detail);
            /* Is 1.3 actually available on this adapter? */
            if (props.apiVersion >= VK_API_VERSION_1_3)
                held("adapter-supports-1.3", "adapter apiVersion >= 1.3");
            else
                refused("adapter-supports-1.3", "adapter apiVersion < 1.3");
        }
    }
    free(devices);
    if (dzn == VK_NULL_HANDLE) { refused("dzn-present", "no Dzn adapter enumerated"); return 0; }

    /* 4. Which of the four features a modern renderer reaches for are available? */
    VkPhysicalDeviceVulkan13Features features13 = {0};
    features13.sType = VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_VULKAN_1_3_FEATURES;
    VkPhysicalDeviceFeatures2 query = {0};
    query.sType = VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_FEATURES_2;
    query.pNext = &features13;
    vkGetPhysicalDeviceFeatures2(dzn, &query);

    /* 1.3-only features live in VkPhysicalDeviceVulkan13Features. */
    struct { const char *name; VkBool32 value; } checks[] = {
        { "synchronization-2",      features13.synchronization2 },
        { "dynamic-rendering",      features13.dynamicRendering },
        { "maintenance-4",          features13.maintenance4 },
        { "private-data",           features13.privateData },
        { "pipeline-creation-cache-control", features13.pipelineCreationCacheControl },
    };
    /* The two a renderer also wants that are VULKAN 1.2, not 1.3. Measured separately so a 1.2 feature is
       never attributed to 1.3 -- that would report the gap one version too wide. */
    VkPhysicalDeviceVulkan12Features features12 = {0};
    features12.sType = VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_VULKAN_1_2_FEATURES;
    VkPhysicalDeviceFeatures2 query12 = {0};
    query12.sType = VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_FEATURES_2;
    query12.pNext = &features12;
    vkGetPhysicalDeviceFeatures2(dzn, &query12);
    struct { const char *name; VkBool32 value; } checks12[] = {
        { "timeline-semaphore",     features12.timelineSemaphore },
        { "buffer-device-address",  features12.bufferDeviceAddress },
    };
    for (unsigned i = 0; i < sizeof(checks) / sizeof(checks[0]); i++) {
        char detail[64];
        snprintf(detail, sizeof(detail), "value=%u", checks[i].value);
        if (checks[i].value) held("feature-1.3", checks[i].name);
        else { printf("refused feature-1.3 %s %s\n", checks[i].name, detail); }
    }

    for (unsigned i = 0; i < sizeof(checks12) / sizeof(checks12[0]); i++) {
        if (checks12[i].value) held("feature-1.2", checks12[i].name);
        else printf("refused feature-1.2 %s value=0\n", checks12[i].name);
    }

    /* Ray tracing is an extension, not a 1.3 feature. Query it separately because gate 4 names it. */
    uint32_t ext_count = 0;
    vkEnumerateDeviceExtensionProperties(dzn, NULL, &ext_count, NULL);
    VkExtensionProperties *exts = malloc(sizeof(VkExtensionProperties) * (ext_count ? ext_count : 1));
    vkEnumerateDeviceExtensionProperties(dzn, NULL, &ext_count, exts);
    const char *wanted[] = { "VK_KHR_ray_tracing_pipeline", "VK_KHR_acceleration_structure",
                             "VK_KHR_ray_query" };
    for (unsigned i = 0; i < 3; i++) {
        int found = 0;
        for (uint32_t e = 0; e < ext_count; e++)
            if (strcmp(exts[e].extensionName, wanted[i]) == 0) found = 1;
        if (found) held("extension", wanted[i]);
        else printf("refused extension %s absent\n", wanted[i]);
    }
    free(exts);

    vkDestroyInstance(instance, NULL);
    return 0;
}
'''


def wsl(script: str, timeout: int = 300) -> dict:
    done = subprocess.run(["wsl", "-d", DISTRO, "--", "bash", "-lc", script],
                          capture_output=True, text=True, encoding="utf-8", errors="replace",
                          timeout=timeout)
    return {"exit": done.returncode, "stdout": (done.stdout or "")[-4000:],
            "stderr": (done.stderr or "")[-800:]}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--receipt", action="store_true")
    args = parser.parse_args(argv[1:])

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    ledger = Ledger(OWN)
    dispatch = Dispatch(OWN, ledger)
    report: dict = {
        "schema": "popit.measure-dzn-13/1",
        "the_claim_under_test": "nvbridge gate 4: 'Dzn is 1.2, the renderer references 1.3 + ray tracing'",
        "why": ("that sentence has been repeated for two turns and never measured here. A blocked gate "
                "described from memory is a claim, not a finding."),
        "host": f"the {DISTRO} WSL distro, where libvulkan_dzn.so is installed",
        "not_the_physical_machine": True,
    }

    write = dispatch.call("write_file", {"path": "runlogs/publish/measure_dzn_13.c", "content": PROBE_C})
    report["written"] = {"path": "runlogs/publish/measure_dzn_13.c", "bytes": write.get("bytes")}
    print(f"  probe written: {write.get('bytes')} bytes")

    steps = []

    def step(name: str, script: str, timeout: int = 300) -> dict:
        row = wsl(script, timeout)
        steps.append({"step": name, **row})
        print(f"  {name:22s} exit={row['exit']}")
        return row

    step("copy", "cp /mnt/f/Documents/systems_orchestration_manager/runlogs/publish/measure_dzn_13.c "
                 "/tmp/measure_dzn_13.c && echo copied")
    built = step("compile", "cc -O1 -o /tmp/measure_dzn_13 /tmp/measure_dzn_13.c -lvulkan 2>&1 | head -8; "
                            "test -x /tmp/measure_dzn_13 && echo built || echo not-built")
    report["built"] = "built" in (built.get("stdout") or "")

    measured = step("measure", "/tmp/measure_dzn_13 2>&1 | grep -Ev '^WARNING' | head -40")
    out = measured.get("stdout") or ""

    # Read the lines by name, as a LIST of rows per name.
    #
    # The first version used a dict keyed by name, so every `feature-1.3` row overwrote the one before it and the
    # receipt recorded ONE feature out of five. A repeatable name needs a list; a dict silently keeps the last.
    held_lines, refused_lines = {}, {}
    for line in out.splitlines():
        parts = line.split(None, 2)
        if len(parts) < 2:
            continue
        state, name = parts[0], parts[1]
        detail = parts[2] if len(parts) > 2 else ""
        if state == "held":
            held_lines.setdefault(name, []).append(detail)
        elif state == "refused":
            refused_lines.setdefault(name, []).append(detail)
    report["held"] = held_lines
    report["refused"] = refused_lines

    def first(name: str) -> str:
        rows = held_lines.get(name) or []
        return rows[0] if rows else ""

    print("\n  held:")
    for name, details in held_lines.items():
        for detail in details:
            print(f"    {name:26s} {detail[:84]}")
    print("  refused:")
    for name, details in refused_lines.items():
        for detail in details:
            print(f"    {name:26s} {detail[:84]}")

    # --- can Shokado emit 1.3 at all? ---------------------------------------
    # The earlier refusal was "that environment does not support this SPIR-V version", which is about the
    # environment rather than the version. Resolve it, because if no environment supports 1.2 either then the
    # version flag is not the way to ask.
    # One explicit command per version, with NO shell variable and NO command substitution.
    #
    # Measured twice: `--spirv=$v` came back as seven empty " refused" rows because PowerShell interpolated $v to
    # empty before wsl ever saw it, and `$(stat -c %s ...)` was executed by POWERSHELL, not the shell -- the
    # error was "stat is not recognized as the name of a cmdlet". That is the same quoting fault the owner named,
    # reproduced inside a probe that was supposed to measure something else. Building each command in Python,
    # with the version spelled out, removes the shell from the question entirely.
    version_commands = []
    for version in ("1.0", "1.1", "1.2", "1.3", "1.4", "1.5", "1.6"):
        out_path = f"/tmp/v{version.replace('.', '_')}.spv"
        version_commands.append(
            f"cd {SHOKADO} && ( ./.build/debug/bin/skd-llc --target=spirv --spirv={version} "
            f"-o {out_path} /tmp/join.sbc >/dev/null 2>&1 && echo {version}-ok || echo {version}-refused )")
    llc = step("skd-llc-versions", " ; ".join(version_commands))
    report["shokado_versions"] = (llc.get("stdout") or "").strip().splitlines()
    print("\n  Shokado spirv versions:")
    for line in report["shokado_versions"]:
        print(f"    {line}")

    # --- the verdict: name the gap precisely --------------------------------
    dzn_version = first("dzn-adapter-api")
    features_available = [name for name in held_lines if name == "feature-1.3"]
    extensions_available = held_lines.get("extension") or []
    report["the_gap_specified"] = {
        "dzn_reports": dzn_version,
        "adapter_supports_1_3": "adapter-supports-1.3" in held_lines,
        "features_available": (held_lines.get("feature-1.3") or []) or
                              [f"none of dynamic-rendering, synchronization-2, timeline-semaphore, "
                               f"buffer-device-address, maintenance-4"],
        "features_1_2_available": held_lines.get("feature-1.2") or [],
        "ray_tracing_extensions": extensions_available,
        "reading": ("the gap is now a list rather than a sentence: exactly which version Dzn reports, which "
                    "1.3 features it answers for, and which ray tracing extensions are present or absent."),
    }

    verdict = {
        "the_probe_compiled": report["built"],
        "the_adapter_version_was_read": "dzn-adapter-api" in held_lines,
        "the_instance_1_3_question_was_asked": ("instance-1.3-created" in held_lines
                                               or "instance-1.3-created" in refused_lines),
        "the_1_3_features_were_queryied_individually": bool(features_available) or bool(
            [name for name in refused_lines if name == "feature-1.3"]),
        "ray_tracing_was_queried": any(name == "extension" for name in
                                       list(held_lines) + list(refused_lines)),
        "shokado_version_support_was_measured": len(report["shokado_versions"]) >= 5,
        "the_gap_is_specified_rather_than_asserted": bool(dzn_version),
    }
    report["verdict"] = verdict
    report["all_held"] = all(verdict.values())
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print()
    for name, held in verdict.items():
        print(f"    {'held    ' if held else 'REFUSED '} {name}")
    print(f"\n  all held: {report['all_held']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": "projects/cua_clientside_control/reports/dzn-13-gap.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="measure-dzn-13", dzn=dzn_version,
                      all_held=report["all_held"], digest=report["digest"])
        print("  receipt: projects/cua_clientside_control/reports/dzn-13-gap.json")
    return 0 if report["all_held"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
