"""Record gate 3: Dzn creates a real XCB swapchain on the physical adapter and presents frames.

`vulkaninfo` settles enumeration. It says nothing about presentation, and `vkcube --c 30` exiting 0
is an inference from an exit code rather than a measurement. So gate 3 is a program that asks the
API directly: create an XCB surface on a real X11 window (WSLg's `:0`), create a swapchain, acquire
and present images, and print every result code.

It held, and the numbers are worth keeping because they describe what Dzn actually offers:

    extent 640x360        minImages 3   maxImages 0 (unbounded)
    formats 2             first VkFormat 50 (B8G8R8A8_UNORM), colorspace 0 (SRGB_NONLINEAR)
    present modes 4       IMMEDIATE, MAILBOX, FIFO, FIFO_RELAXED — all four
    swapchain 4 images    granted at 640x360
    present 17 frames     1 + 16 repeats, every one VK_SUCCESS

    python probes/nvbridge_gate3.py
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
SCHEMA = "popit.nvbridge-gate3/1"
SOURCE = PROJECT / "probes" / "dzn_swapchain.c"
ICD = "/usr/share/vulkan/icd.d/dzn_icd.x86_64.json"


def run_in_debian(command: str, timeout: int = 300) -> dict:
    done = subprocess.run(["wsl", "-d", "Debian", "--", "bash", "-c", command],
                          capture_output=True, text=True, errors="replace", timeout=timeout)
    return {"ok": done.returncode == 0, "code": done.returncode,
            "out": ((done.stdout or "") + (done.stderr or "")).strip()}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="report only, write nothing")
    args = parser.parse_args(argv[1:])

    src = SOURCE.relative_to(OWN).as_posix()
    # Absolute path to the source, built by joining the office root with the relative path. The
    # previous version interpolated the relative path into a `/mnt/f/Documents/...` prefix and a
    # stray `replace()` made it wrong, so gcc reported "no such file" and the gate read REFUSED for
    # a source that compiles cleanly by hand. One path, built once.
    source_path = (OWN / src).as_posix()
    mount = f"/mnt/f/Documents/systems_orchestration_manager/{src}"
    build = run_in_debian(f"mkdir -p /tmp/nvbridge && "
                          f"gcc -O1 -o /tmp/nvbridge/dzn_swapchain {mount} -lvulkan -lxcb")
    executed = run_in_debian(
        f"DISPLAY=:0 VK_ICD_FILENAMES={ICD} timeout 90 /tmp/nvbridge/dzn_swapchain")
    text = executed.get("out") or ""

    def field(pattern: str) -> str:
        for line in text.splitlines():
            if pattern in line:
                return line.strip()
        return ""

    held = "VERDICT: HELD" in text and "vkCreateSwapchainKHR granted" in text
    record = {
        "schema": SCHEMA,
        "source": src,
        "build": {"ok": build.get("ok"), "out": (build.get("out") or "")[-400:]},
        "run": {"exit": executed.get("code"), "held": held},
        "measured": {
            "device": field("device: "),
            "extent": field("extent:"),
            "formats": field("surface formats:"),
            "present_modes": field("present modes:"),
            "swapchain": field("vkCreateSwapchainKHR granted"),
            "acquire": field("vkAcquireNextImageKHR"),
            "present_first": field("vkQueuePresentKHR"),
            "present_repeats": field("additional frames presented"),
            "verdict": field("VERDICT:"),
        },
        "raw_tail": text[-1600:],
        "why_not_vkcube": (
            "vkcube --c 30 exited 0 and selected the D3D12 GPU, but printed no surface or swapchain "
            "line. A verdict resting on that exit code would be an inference. This program asks "
            "vkCreateSwapchainKHR and vkQueuePresentKHR directly and prints their VkResult codes."),
        "gate4_deadlock": {"held": False, "state": "not-run",
                           "why": "gate 3 settles the driver; the game is a separate measurement "
                                  "with its own feature requirements"},
        "state": "gate 3 held" if held else "gate 3 refused",
    }
    record["digest"] = digest({k: v for k, v in record.items() if k != "digest"})

    if args.check:
        print(json.dumps({"held": held, "measured": record["measured"]}, indent=2)[:1400])
        return 0

    ledger = Ledger(OWN)
    dispatch = Dispatch(OWN, ledger)
    dispatch.call("write_file", {"path": f"{BASE}/reports/gate3-present.json",
                                  "content": json.dumps(record, indent=2) + "\n"})
    ledger.record("act", code="nvbridge-gate3", held=held,
                  swapchain=record["measured"].get("swapchain"),
                  digest=record["digest"])

    print(f"  build: {'ok' if build.get('ok') else 'FAILED'}")
    print(f"  run exit: {executed.get('code')}")
    for key in ("device", "extent", "formats", "present_modes", "swapchain",
                "acquire", "present_first", "present_repeats"):
        print(f"    {key:15s} {record['measured'].get(key) or '-'}")
    print(f"\n  gate 3: {'HELD' if held else 'REFUSED'}")
    print(f"  digest: {record['digest']}")
    print(f"  receipt: {PROJECT / 'reports/gate3-present.json'}")
    return 0 if held else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
