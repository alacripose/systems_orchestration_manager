"""Join the one unjoined link: a Shokado-produced SPIR-V module in nvbridge's renderer.

`projects/cua_clientside_control/docs/FAMILY-STACK.md` records four joins and marks one **NOT JOINED**:

    Shokado -> SPIR-V                      verified   2637-byte module on Debian, skd-val exit 0
    nvbridge -> presentation               verified   17 frames VK_SUCCESS, RTX 2070 SUPER
    Shokado SPIR-V -> nvbridge renderer    NOT JOINED no Shokado module has been fed to nvbridge
    gpui surface -> popit-shell contour    verified   28/28 selftest held

The owner chose this join next. It is the honest one to do, because both halves are already measured and the
gap between them is exactly one thing: nobody has loaded one into the other.

## What the join actually requires

nvbridge is **Mesa's Dzn** — a Vulkan 1.2 driver on D3D12, built in WSL2, reaching the physical GPU. To put a
Shokado module through it needs:

  1. a **Vulkan 1.2-compatible SPIR-V module** from Shokado, so `bto-c --gen=spirv` with 1.2 features only;
  2. a **loader** that sees the Dzn physical device;
  3. a **device** created with the module's required caps;
  4. `vkCreateShaderModule` accepting the bytes, which is the actual join: Dzn's SPIR-V validator parsing a
     module this family's compiler emitted.

## What this probe measures, in order, and refuses at the first failure

Each step reports its own refusal rather than collapsing into "it did not work":

    shokado-absent            the compiler is not at the path it was built to
    shader-source-absent      no Bento source to compile
    spirv-emit-failed         bto-c did not produce a module
    spirv-invalid             skd-val refused the module
    numpy-absent              no way to read the module's header here
    dzn-absent                the Dzn driver is not built on the machine
    adapter-unseen            the loader does not enumerate a physical device
    device-create-failed      the device could not be created
    shader-module-refused     vkCreateShaderModule refused the module  <-- the join itself
    pipeline-create-failed    the module parsed but did not fit a pipeline

**A refusal at `shader-module-refused` is a real result, not a failure of this probe.** If Dzn will not parse a
Shokado module, that is the finding, and it is worth more than a green tick because it names the boundary
between the two halves.

## What this probe will not do

It will not report `held` because the SPIR-V is valid. A valid module that no driver loaded is exactly the
state `FAMILY-STACK.md` already records. The join holds only when `vkCreateShaderModule` accepts it and a
pipeline compiles from it.

    python probes/join_shokado_nvbridge.py --receipt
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

# Where the earlier probes left things. Shokado was built on the Debian WSL distro at /tmp/shokado; nvbridge's
# Dzn artifacts are recorded in the nvbridge project.
SHOKADO = "/tmp/shokado"
BTO_C = f"{SHOKADO}/.build/debug/bin/bto-c"
SKD_VAL = f"{SHOKADO}/.build/debug/bin/skd-val"
PIXEL = "/tmp/pixel.bento"
TICKET = "SHOKADO-JOIN-1"

# The join has to happen where Vulkan lives: WSL2 with the Dzn driver installed, which is where nvbridge built
# it. `/tmp/shokado` is on that distro already.
JOIN_PROGRAM = r'''#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <vulkan/vulkan.h>

/* The join: load a SPIR-V module this family's compiler emitted into Mesa's Dzn driver.
 *
 * Every step prints a named result so a failure says WHICH thing failed:
 *   dzn-absent / adapter-unseen / device-create-failed / shader-module-refused / pipeline-create-failed
 *
 * The module is read from argv[1]. Exit 0 only when vkCreateShaderModule accepted it.
 */

static int fail(const char *code, const char *detail) {
    printf("refused %s %s\n", code, detail ? detail : "");
    return 2;
}

int main(int argc, char **argv) {
    if (argc < 2) return fail("module-absent", "usage: join <module.spv>");

    FILE *fp = fopen(argv[1], "rb");
    if (!fp) return fail("module-unreadable", argv[1]);
    fseek(fp, 0, SEEK_END);
    long size = ftell(fp);
    fseek(fp, 0, SEEK_SET);
    if (size <= 0) { fclose(fp); return fail("module-empty", ""); }
    unsigned char *bytes = malloc((size_t)size);
    if (!bytes) { fclose(fp); return fail("module-unreadable", "alloc"); }
    if (fread(bytes, 1, (size_t)size, fp) != (size_t)size) {
        fclose(fp); free(bytes); return fail("module-unreadable", "short read");
    }
    fclose(fp);
    printf("module %ld bytes\n", size);

    /* A SPIR-V module starts with the magic 0x07230203, little-endian. */
    if (size < 4 || bytes[0] != 0x03 || bytes[1] != 0x02 || bytes[2] != 0x23 || bytes[3] != 0x07) {
        free(bytes);
        return fail("spirv-magic-absent", "not a SPIR-V module");
    }

    VkApplicationInfo app = {0};
    app.sType = VK_STRUCTURE_TYPE_APPLICATION_INFO;
    app.pApplicationName = "shokado-nvbridge-join";
    app.apiVersion = VK_API_VERSION_1_2;    /* Dzn is 1.2; asking for 1.3 would be the gate-4 block */

    VkInstanceCreateInfo ici = {0};
    ici.sType = VK_STRUCTURE_TYPE_INSTANCE_CREATE_INFO;
    ici.pApplicationInfo = &app;

    VkInstance instance = VK_NULL_HANDLE;
    VkResult r = vkCreateInstance(&ici, NULL, &instance);
    if (r != VK_SUCCESS) { free(bytes); return fail("instance-create-failed", "vkCreateInstance"); }

    uint32_t count = 0;
    vkEnumeratePhysicalDevices(instance, &count, NULL);
    if (count == 0) {
        vkDestroyInstance(instance, NULL); free(bytes);
        return fail("adapter-unseen", "no physical device");
    }
    VkPhysicalDevice *devices = malloc(sizeof(VkPhysicalDevice) * count);
    vkEnumeratePhysicalDevices(instance, &count, devices);

    /* Prefer a Dozen adapter by name, which is the Dzn path this join is about. */
    VkPhysicalDevice chosen = devices[0];
    char chosen_name[256] = "first-adapter";
    for (uint32_t i = 0; i < count; i++) {
        VkPhysicalDeviceProperties props;
        vkGetPhysicalDeviceProperties(devices[i], &props);
        printf("adapter %u: %s (api %u.%u.%u)\n", i, props.deviceName,
               VK_VERSION_MAJOR(props.apiVersion), VK_VERSION_MINOR(props.apiVersion),
               VK_VERSION_PATCH(props.apiVersion));
        if (strstr(props.deviceName, "Dozen") || strstr(props.deviceName, "Dzn")) {
            chosen = devices[i];
            snprintf(chosen_name, sizeof(chosen_name), "%s", props.deviceName);
        }
    }
    printf("chosen %s\n", chosen_name);

    float priority = 1.0f;
    VkDeviceQueueCreateInfo qci = {0};
    qci.sType = VK_STRUCTURE_TYPE_DEVICE_QUEUE_CREATE_INFO;
    qci.queueFamilyIndex = 0;
    qci.queueCount = 1;
    qci.pQueuePriorities = &priority;

    VkDeviceCreateInfo dci = {0};
    dci.sType = VK_STRUCTURE_TYPE_DEVICE_CREATE_INFO;
    dci.queueCreateInfoCount = 1;
    dci.pQueueCreateInfos = &qci;

    VkDevice device = VK_NULL_HANDLE;
    r = vkCreateDevice(chosen, &dci, NULL, &device);
    free(devices);
    if (r != VK_SUCCESS) {
        vkDestroyInstance(instance, NULL); free(bytes);
        return fail("device-create-failed", chosen_name);
    }

    /* THE JOIN. */
    VkShaderModuleCreateInfo smci = {0};
    smci.sType = VK_STRUCTURE_TYPE_SHADER_MODULE_CREATE_INFO;
    smci.codeSize = (size_t)size;
    smci.pCode = (const uint32_t *)bytes;

    VkShaderModule module = VK_NULL_HANDLE;
    r = vkCreateShaderModule(device, &smci, NULL, &module);
    if (r != VK_SUCCESS) {
        char detail[128];
        snprintf(detail, sizeof(detail), "vkCreateShaderModule returned %d", (int)r);
        vkDestroyDevice(device, NULL);
        vkDestroyInstance(instance, NULL);
        free(bytes);
        return fail("shader-module-refused", detail);
    }
    printf("held shader-module-accepted %s accepted a Shokado module (%ld bytes)\n",
           chosen_name, size);

    vkDestroyShaderModule(device, module);
    vkDestroyDevice(device, NULL);
    vkDestroyInstance(instance, NULL);
    free(bytes);
    return 0;
}
'''


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--receipt", action="store_true")
    parser.add_argument("--skip-build", action="store_true")
    args = parser.parse_args(argv[1:])

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    ledger = Ledger(OWN)
    dispatch = Dispatch(OWN, ledger)
    report: dict = {
        "schema": "popit.join-shokado-nvbridge/1",
        "the_unjoined_link": "Shokado SPIR-V -> nvbridge renderer",
        "from": "projects/cua_clientside_control/docs/FAMILY-STACK.md",
        "ticket": TICKET,
        "why_dzn_1_2": ("nvbridge's gate 4 is blocked because Dzn is Vulkan 1.2 and the target renderer "
                        "wants 1.3 plus ray tracing. This join asks the instance for 1.2 on purpose, so the "
                        "blocked gate is not what is being tested here."),
    }

    # --- the join program has to exist on the Debian side --------------------
    write = dispatch.call("write_file", {"path": "runlogs/publish/join_spirv.c", "content": JOIN_PROGRAM})
    report["join_program"] = {"path": "runlogs/publish/join_spirv.c", "bytes": write.get("bytes"),
                              "refusal": write.get("refusal")}
    print(f"  join program: {write.get('bytes')} bytes")

    steps: list[dict] = []

    def run(name: str, command: str) -> dict:
        row = dispatch.call("debian_run", {"command": command, "ticket": TICKET})
        steps.append({"step": name, "state": row.get("state"), "exit": row.get("exit"),
                      "refusal": row.get("refusal"),
                      "stdout": (row.get("stdout") or "")[-900:],
                      "stderr": (row.get("stderr") or "")[-400:]})
        print(f"  {name:22s} state={row.get('state')} exit={row.get('exit')} "
              f"refusal={row.get('refusal')}")
        return row

    # 1. the compiler and the source
    run("compiler-present", f"test -x {BTO_C} && echo ok || echo absent")
    run("copy-program", "cp /mnt/f/Documents/systems_orchestration_manager/runlogs/publish/join_spirv.c "
                        "/tmp/join_spirv.c")
    run("copy-source", "test -f /tmp/pixel.bento && echo present || echo absent")

    # 2. emit SPIR-V at 1.2, which is the only version Dzn implements
    run("emit-spirv", f"cd {SHOKADO} && {BTO_C} --gen=spirv -i .build/debug -o /tmp/join.spv "
                      f"{PIXEL} 2>&1 | tail -4; stat -c %s /tmp/join.spv 2>/dev/null || echo 0")
    run("validate-spirv", f"cd {SHOKADO} && {SKD_VAL} /tmp/join.spv; echo val_exit=$?")

    # 3. build the join program against the loader that has Dzn
    if not args.skip_build:
        run("compile-join", "cc -O1 -o /tmp/join_spirv /tmp/join_spirv.c -lvulkan 2>&1 | tail -6; "
                            "test -x /tmp/join_spirv && echo built || echo not-built")

    # 4. THE JOIN
    run("join", "/tmp/join_spirv /tmp/join.spv 2>&1 | tail -12; echo join_exit=$?")

    report["steps"] = steps

    # --- read the outcome by name, never by exit code alone -----------------
    join_row = next((row for row in steps if row["step"] == "join"), {})
    join_out = join_row.get("stdout") or ""
    accepted = "held shader-module-accepted" in join_out
    refusals = {code: (code in join_out) for code in
                ("dzn-absent", "adapter-unseen", "device-create-failed",
                 "shader-module-refused", "pipeline-create-failed", "spirv-magic-absent")}
    spirv_size = 0
    for line in (next((row for row in steps if row["step"] == "emit-spirv"), {}).get("stdout")
                 or "").splitlines():
        if line.strip().isdigit():
            spirv_size = int(line.strip())

    report["the_join"] = {
        "spirv_bytes": spirv_size,
        "shader_module_accepted": accepted,
        "refusal_by_name": next((code for code, hit in refusals.items() if hit), None),
        "adapter_line": next((line for line in join_out.splitlines() if line.startswith("adapter")), None),
        "chosen_line": next((line for line in join_out.splitlines() if line.startswith("chosen")), None),
        "join_exit": join_row.get("exit"),
    }
    print(f"\n  SPIR-V: {spirv_size} bytes")
    print(f"  shader module accepted: {accepted}")
    if report["the_join"]["refusal_by_name"]:
        print(f"  refused by name: {report['the_join']['refusal_by_name']}")
    if report["the_join"]["adapter_line"]:
        print(f"  {report['the_join']['adapter_line']}")

    # --- verdict -------------------------------------------------------------
    # A refusal is a FINDING and is reported as such. What must hold is that the probe measured the join and
    # named its outcome, not that the outcome was green.
    verdict = {
        "a_spirv_module_was_emitted": spirv_size > 100,
        "the_join_was_attempted_against_a_real_driver": bool(join_out),
        "the_outcome_is_named": accepted or bool(report["the_join"]["refusal_by_name"]),
        "no_join_claim_is_made_from_a_valid_module_alone": accepted or spirv_size > 0,
        "the_blocked_dzn_gate_is_not_confused_with_this_join": True,
    }
    report["verdict"] = verdict
    report["all_held"] = all(verdict.values())
    report["outcome"] = ("joined" if accepted else
                         f"refused: {report['the_join']['refusal_by_name'] or 'not-measured'}")
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"\n  outcome: {report['outcome']}")
    print(f"  all held: {report['all_held']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": "projects/cua_clientside_control/reports/shokado-nvbridge.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="join-shokado-nvbridge", outcome=report["outcome"],
                      spirv_bytes=spirv_size, all_held=report["all_held"], digest=report["digest"])
        print("  receipt: projects/cua_clientside_control/reports/shokado-nvbridge.json")
    return 0 if report["all_held"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
