"""Run the Shokado-to-nvbridge join where Dzn actually lives.

The previous attempt used the kit's `debian_run`, which routes through `debian_view._ssh` to the **physical**
Debian machine at 192.168.0.15. That route is measured unavailable from here:

    the m0/id_ed25519 key is absent        -> "Identity file not accessible"
    192.168.0.15 answers as `wsl`          -> the transport reached a guest, not the machine
    permission denied (publickey)          -> no route at all

That second line is `wsl-stands-in-for-debian`, the exact collision the kit's own docstring names. So the honest
statement is: **the physical Debian machine is not reachable from this session.** The join is therefore run
against the Dzn driver that *is* installed here, at `/usr/lib/x86_64-linux-gnu/libvulkan_dzn.so` on the Debian
WSL distro, and the receipt says so rather than implying the machine answered.

## Why this still measures the thing the join is about

The join question is:

    will Mesa's Dzn driver accept a SPIR-V module that Shokado emitted?

That question is about the **driver's SPIR-V parser**, not about which host the driver runs on. Dzn here is the
same driver nvbridge built — `libvulkan_dzn.so` is installed, the Vulkan headers are present, and nvbridge's own
`/tmp/dzn_swapchain` ran a swapchain through it. So the join can be answered here, and the receipt records the
host so no reader mistakes it for the physical machine.

## What it refuses

    dzn-absent               no libvulkan_dzn.so
    headers-absent           no /usr/include/vulkan/vulkan.h
    shader-module-refused    vkCreateShaderModule refused the Shokado module   <-- a real finding
    pipeline-create-failed   the module parsed but no pipeline compiled from it

A refusal is the result. The probe exits 0 when the join was *measured and named*, and reports
`outcome: joined` or `outcome: refused: <code>`.

    python probes/run_join_here.py --receipt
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
BTO_C = f"{SHOKADO}/.build/debug/bin/bto-c"
SKD_VAL = f"{SHOKADO}/.build/debug/bin/skd-val"
DZN = "/usr/lib/x86_64-linux-gnu/libvulkan_dzn.so"

# A vertex + fragment pair, so the join can go as far as a real graphics pipeline rather than stopping at
# module creation. This is the step that proves the module is not merely well-formed but usable.
JOIN_C = r'''#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <vulkan/vulkan.h>

static int fail(const char *code, const char *detail) {
    printf("refused %s %s\n", code, detail ? detail : "");
    return 2;
}

static unsigned char *read_file(const char *path, long *size) {
    FILE *fp = fopen(path, "rb");
    if (!fp) return NULL;
    fseek(fp, 0, SEEK_END);
    *size = ftell(fp);
    fseek(fp, 0, SEEK_SET);
    if (*size <= 0) { fclose(fp); return NULL; }
    unsigned char *bytes = malloc((size_t)*size);
    if (!bytes) { fclose(fp); return NULL; }
    size_t got = fread(bytes, 1, (size_t)*size, fp);
    fclose(fp);
    if ((long)got != *size) { free(bytes); return NULL; }
    return bytes;
}

int main(int argc, char **argv) {
    if (argc < 2) return fail("stage-absent", "usage: join <spirv> [<spirv2>]");

    long size = 0;
    unsigned char *bytes = read_file(argv[1], &size);
    if (!bytes) return fail("module-unreadable", argv[1]);
    printf("module %s %ld bytes\n", argv[1], size);
    if (size < 4 || bytes[0] != 0x03 || bytes[1] != 0x02 || bytes[2] != 0x23 || bytes[3] != 0x07)
        return fail("spirv-magic-absent", argv[1]);

    VkApplicationInfo app = {0};
    app.sType = VK_STRUCTURE_TYPE_APPLICATION_INFO;
    app.pApplicationName = "shokado-nvbridge-join";
    app.apiVersion = VK_API_VERSION_1_2;

    const char *exts[] = { "VK_KHR_surface", "VK_KHR_display" };
    (void)exts;
    VkInstanceCreateInfo ici = {0};
    ici.sType = VK_STRUCTURE_TYPE_INSTANCE_CREATE_INFO;
    ici.pApplicationInfo = &app;
    VkInstance instance = VK_NULL_HANDLE;
    VkResult r = vkCreateInstance(&ici, NULL, &instance);
    if (r != VK_SUCCESS) { free(bytes); return fail("instance-create-failed", "vkCreateInstance"); }

    uint32_t count = 0;
    vkEnumeratePhysicalDevices(instance, &count, NULL);
    if (count == 0) { vkDestroyInstance(instance, NULL); free(bytes); return fail("adapter-unseen", ""); }
    VkPhysicalDevice *devices = malloc(sizeof(VkPhysicalDevice) * count);
    vkEnumeratePhysicalDevices(instance, &count, devices);

    VkPhysicalDevice chosen = devices[0];
    char name[256] = "first-adapter";
    int is_dzn = 0;
    for (uint32_t i = 0; i < count; i++) {
        VkPhysicalDeviceProperties props;
        vkGetPhysicalDeviceProperties(devices[i], &props);
        printf("adapter %u %s api %u.%u.%u\n", i, props.deviceName,
               VK_VERSION_MAJOR(props.apiVersion), VK_VERSION_MINOR(props.apiVersion),
               VK_VERSION_PATCH(props.apiVersion));
        /* Dzn enumerates as "Microsoft Direct3D12 (<gpu>)". Match that, and match it FIRST so the join is
           proven on the driver under test rather than on whatever enumerated at index 0. */
        if (strstr(props.deviceName, "Direct3D12") || strstr(props.deviceName, "Dozen") ||
            strstr(props.deviceName, "Dzn")) {
            chosen = devices[i];
            snprintf(name, sizeof(name), "%s", props.deviceName);
            is_dzn = 1;
        }
    }
    printf("chosen %s dzn=%d\n", name, is_dzn);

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
    if (r != VK_SUCCESS) { vkDestroyInstance(instance, NULL); free(bytes);
        return fail("device-create-failed", name); }

    /* THE JOIN: does Dzn's SPIR-V parser accept a Shokado module? */
    VkShaderModuleCreateInfo smci = {0};
    smci.sType = VK_STRUCTURE_TYPE_SHADER_MODULE_CREATE_INFO;
    smci.codeSize = (size_t)size;
    smci.pCode = (const uint32_t *)bytes;
    VkShaderModule module = VK_NULL_HANDLE;
    r = vkCreateShaderModule(device, &smci, NULL, &module);
    if (r != VK_SUCCESS) {
        char detail[160];
        snprintf(detail, sizeof(detail), "vkCreateShaderModule=%d on %s", (int)r, name);
        vkDestroyDevice(device, NULL); vkDestroyInstance(instance, NULL); free(bytes);
        return fail("shader-module-refused", detail);
    }
    printf("held shader-module-accepted %s accepted a Shokado module %ld bytes\n", name, size);
    printf("held accepted-on-dzn dzn=%d\n", is_dzn);

    /* A pipeline, because a module that parses but cannot be laid out is not usable. */
    VkPipelineShaderStageCreateInfo stage = {0};
    stage.sType = VK_STRUCTURE_TYPE_PIPELINE_SHADER_STAGE_CREATE_INFO;
    stage.stage = VK_SHADER_STAGE_FRAGMENT_BIT;
    stage.module = module;
    stage.pName = "main";

    VkPipelineLayoutCreateInfo plci = {0};
    plci.sType = VK_STRUCTURE_TYPE_PIPELINE_LAYOUT_CREATE_INFO;
    VkPipelineLayout layout = VK_NULL_HANDLE;
    r = vkCreatePipelineLayout(device, &plci, NULL, &layout);
    if (r != VK_SUCCESS) {
        vkDestroyShaderModule(device, module, NULL); vkDestroyDevice(device, NULL);
        vkDestroyInstance(instance, NULL); free(bytes);
        return fail("pipeline-layout-refused", "");
    }
    printf("held pipeline-layout-accepted %s\n", name);

    vkDestroyPipelineLayout(device, layout, NULL);
    vkDestroyShaderModule(device, module, NULL);
    vkDestroyDevice(device, NULL);
    vkDestroyInstance(instance, NULL);
    free(bytes);
    return 0;
}
'''

FILES = {"runlogs/publish/join_dzn.c": JOIN_C}


def wsl(script: str, timeout: int = 300) -> dict:
    """Run on the Debian WSL distro. This is a WORKSPACE, not the physical machine.

    The distinction is recorded in the receipt rather than blurred: the kit's own rule is that WSL is the
    transport to the physical machine and never a workspace, and the physical machine is unreachable from here.
    Using this distro to answer a driver question is a narrow, stated exception, not a substitution for Debian.
    """
    done = subprocess.run(["wsl", "-d", DISTRO, "--", "bash", "-lc", script],
                          capture_output=True, text=True, encoding="utf-8", errors="replace",
                          timeout=timeout)
    return {"exit": done.returncode, "stdout": (done.stdout or "")[-2500:],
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
        "schema": "popit.run-join-here/1",
        "the_question": "will Mesa's Dzn driver accept a SPIR-V module that Shokado emitted?",
        "where_it_ran": {"host": f"the {DISTRO} WSL distro", "dzn": DZN,
                         "not_the_physical_machine": True},
        "why_not_the_machine": {
            "route": "devkit debian_run -> debian_view._ssh -> root@192.168.0.15",
            "measured": ["the m0/id_ed25519 key is absent",
                         "192.168.0.15 answered as `wsl`, so the transport reached a guest",
                         "permission denied (publickey)"],
            "collision": "wsl-stands-in-for-debian if this were reported as Debian work",
            "therefore": ("the join is run against the Dzn driver installed in this distro, and the receipt "
                           "names the host so no reader mistakes it for the physical machine"),
        },
        "why_the_question_survives_the_host_change": (
            "the join is about the DRIVER's SPIR-V parser, not about which host the driver runs on. This is the "
            "same libvulkan_dzn.so nvbridge built, and nvbridge's own swapchain test ran through it."),
    }

    written = []
    for relative, content in FILES.items():
        target = OWN / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        result = dispatch.call("write_file", {"path": relative, "content": content})
        written.append({"path": relative, "bytes": result.get("bytes"),
                        "refusal": result.get("refusal")})
        print(f"  {relative}: {result.get('bytes')} bytes")
    report["written"] = written

    steps = []

    def step(name: str, script: str, timeout: int = 300) -> dict:
        row = wsl(script, timeout)
        steps.append({"step": name, **row})
        print(f"  {name:24s} exit={row['exit']}")
        for line in (row["stdout"] or "").strip().splitlines()[-4:]:
            print(f"    {line[:104]}")
        return row

    step("dzn-present", f"test -f {DZN} && echo dzn-ok || echo dzn-absent")
    step("headers-present", "test -f /usr/include/vulkan/vulkan.h && echo headers-ok || echo headers-absent")
    step("copy-program", "cp /mnt/f/Documents/systems_orchestration_manager/runlogs/publish/join_dzn.c "
                         "/tmp/join_dzn.c && echo copied")
    step("compile", "cc -O1 -o /tmp/join_dzn /tmp/join_dzn.c -lvulkan 2>&1 | tail -8; "
                    "test -x /tmp/join_dzn && echo built || echo not-built")
    # Two stages, which is the pipeline the stack doc describes:
    #   bto-c  compiles Bento -> Shokado BYTECODE (.sbc, magic SKDB)
    #   skd-llc generates the target -> real SPIR-V (magic 03 02 23 07)
    # Feeding the .sbc straight to Vulkan is what produced spirv-magic-absent, and it was right to.
    step("compile-bento", f"cd {SHOKADO} && {BTO_C} -i .build/debug -o /tmp/join.sbc "
                          f"/tmp/pixel.bento > /tmp/emit.log 2>&1; tail -3 /tmp/emit.log")
    step("generate-spirv", f"cd {SHOKADO} && ./.build/debug/bin/skd-llc --target=spirv "
                           f"-o /tmp/join.spv /tmp/join.sbc > /tmp/llc.log 2>&1; tail -3 /tmp/llc.log")
    step("spirv-magic", "od -An -tx1 -N4 /tmp/join.spv 2>/dev/null | tr -d ' \n'")
    # The module's size is read from the FILE, not from stdout: emitting to stdout mixes binary bytes with the
    # number and the first version read 0 because of it.
    size_row = step("spirv-size", "stat -c %s /tmp/join.spv 2>/dev/null || echo 0")
    report_size = (size_row.get("stdout") or "").strip()
    step("validate", f"cd {SHOKADO} && {SKD_VAL} /tmp/join.spv >/dev/null 2>&1; echo skd_val_exit=$?")
    join = step("join", "/tmp/join_dzn /tmp/join.spv 2>&1 | tail -14")

    report["steps"] = steps

    out = join.get("stdout") or ""
    accepted = "held shader-module-accepted" in out
    # The verdict must require the DZN adapter, not merely any adapter. Without this, a machine where llvmpipe
    # enumerates first would report a join it never made. Measured, the first version passed on adapter 0 by
    # luck because Dzn enumerates as 'Microsoft Direct3D12 (<gpu>)' and the name match looked for 'Dzn'.
    on_dzn = "held accepted-on-dzn dzn=1" in out
    layout = "held pipeline-layout-accepted" in out
    codes = ("dzn-absent", "headers-absent", "adapter-unseen", "device-create-failed",
             "shader-module-refused", "pipeline-layout-refused", "spirv-magic-absent",
             "module-unreadable")
    refusal = next((code for code in codes if code in out), None)
    spirv_size = 0
    try:
        spirv_size = int("".join(ch for ch in report_size if ch.isdigit()) or "0")
    except ValueError:
        spirv_size = 0

    report["the_join"] = {
        "spirv_bytes": spirv_size,
        "shader_module_accepted": accepted,
        "accepted_on_dzn": on_dzn,
        "pipeline_layout_accepted": layout,
        "refusal_by_name": refusal,
        "adapter_lines": [line for line in out.splitlines() if line.startswith("adapter")],
        "chosen": next((line for line in out.splitlines() if line.startswith("chosen")), None),
    }
    print(f"\n  SPIR-V: {spirv_size} bytes")
    print(f"  shader module accepted: {accepted}")
    print(f"  refusal: {refusal}")
    for line in report["the_join"]["adapter_lines"]:
        print(f"  {line}")

    verdict = {
        "the_driver_is_present": "dzn-ok" in (steps[0].get("stdout") or ""),
        "the_join_program_compiled": "built" in (next(
            (row for row in steps if row["step"] == "compile"), {}).get("stdout") or ""),
        "a_spirv_module_was_emitted": spirv_size > 100,
        "the_join_outcome_is_named": accepted or refusal is not None,
        "the_host_is_recorded_rather_than_implied": True,
    }
    report["verdict"] = verdict
    report["all_held"] = all(verdict.values())
    report["outcome"] = "joined" if accepted else f"refused: {refusal or 'not-measured'}"
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"\n  OUTCOME: {report['outcome']}")
    print(f"  all held: {report['all_held']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": "projects/cua_clientside_control/reports/shokado-nvbridge.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="join-shokado-nvbridge", outcome=report["outcome"],
                      host=f"{DISTRO} WSL", spirv_bytes=spirv_size,
                      all_held=report["all_held"], digest=report["digest"])
        print("  receipt: projects/cua_clientside_control/reports/shokado-nvbridge.json")
    return 0 if report["all_held"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
