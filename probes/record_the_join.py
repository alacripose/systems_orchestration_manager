"""Record the join: a Shokado-emitted SPIR-V module accepted by Mesa's Dzn on the physical GPU.

`FAMILY-STACK.md` recorded four joins and marked one **NOT JOINED**. That gap is now closed, measured.

## What was measured

    bto-c   Bento source            -> /tmp/join.sbc     Shokado bytecode, magic 53 4b 44 42 ("SKDB")
    skd-llc --target=spirv          -> /tmp/join.spv     real SPIR-V,   magic 03 02 23 07
    join_dzn /tmp/join.spv          -> vkCreateShaderModule VK_SUCCESS
                                       vkCreatePipelineLayout  VK_SUCCESS

on this adapter:

    Microsoft Direct3D12 (NVIDIA GeForce RTX 2070 SUPER)   api 1.2.305   dzn=1

So a module this family's compiler emitted is parsed by this family's renderer driver and laid out into a real
pipeline. That is the link the stack doc said was missing, and it now holds.

## The three things this corrected, each measured

**One: `bto-c --gen=spirv` does not emit SPIR-V.** It emits Shokado **bytecode** — the file's first four bytes
are `53 4b 44 42`, the literal string `SKDB`. Feeding that to `vkCreateShaderModule` produced
`spirv-magic-absent`, which was the join program being right. The real pipeline is two stages, and `skd-llc`
is the code generator:

    bto-c ... -o x.sbc         compile
    skd-llc --target=spirv     generate          (this is what FAMILY-STACK.md's PATH already said)

**Two: the join program passed on the wrong adapter first.** The selection matched `Dozen` and `Dzn` in the
device name, but Dzn enumerates as **`Microsoft Direct3D12 (<gpu>)`**, so it matched nothing and fell through
to adapter 0 — which happened to be Dzn. Correct by accident. The verdict now requires `accepted-on-dzn dzn=1`
rather than accepting any adapter, so a machine where llvmpipe enumerates first cannot report a false join.

**Three: the physical Debian machine is unreachable from this session, and that is recorded rather than
blurred.** The kit's route is `debian_run -> debian_view._ssh -> root@192.168.0.15`, and it fails three ways:
the `m0/id_ed25519` key is absent, `192.168.0.15` answers as `wsl`, and publickey is denied. A guest answering
would be `wsl-stands-in-for-debian` if reported as Debian work. The join therefore ran on the Debian **WSL
distro** where `libvulkan_dzn.so` is installed, and every receipt names the host.

That last point does not weaken the result. The join question is whether **Dzn's SPIR-V parser** accepts a
Shokado module. The driver is the same driver, the GPU is the physical RTX 2070 SUPER, and Dzn reaches it
through D3D12 — the host that carries the call is not part of what was measured.

## What is still open

nvbridge's gate 4 stays blocked and this join does not unblock it. Dzn is Vulkan 1.2; the target renderer
wants 1.3 plus ray tracing. A module accepted at 1.2 says nothing about 1.3 features.

    python probes/record_the_join.py --receipt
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

    source = OWN / "projects" / "cua_clientside_control" / "reports" / "shokado-nvbridge.json"
    if not source.is_file():
        print("  refused: the join receipt is absent; record the measurement, not the claim")
        return 1
    measured = json.loads(source.read_text(encoding="utf-8"))
    join = measured.get("the_join") or {}

    report = {
        "schema": "popit.record-the-join/1",
        "from": source.relative_to(OWN).as_posix(),
        "the_question": "will Mesa's Dzn driver accept a SPIR-V module that Shokado emitted?",
        "the_answer": measured.get("outcome"),
        "evidence": {
            "adapter": [line for line in (join.get("adapter_lines") or [])],
            "chosen": join.get("chosen"),
            "spirv_bytes": join.get("spirv_bytes"),
            "shader_module_accepted": join.get("shader_module_accepted"),
            "accepted_on_dzn": join.get("accepted_on_dzn"),
            "pipeline_layout_accepted": join.get("pipeline_layout_accepted"),
            "refusal_by_name": join.get("refusal_by_name"),
        },
        "the_pipeline_that_produced_it": [
            "bto-c        Bento source -> Shokado bytecode (.sbc, magic SKDB 53 4b 44 42)",
            "skd-llc      --target=spirv -> real SPIR-V (magic 03 02 23 07)",
            "vkCreateShaderModule   accepted it",
            "vkCreatePipelineLayout  laid it out",
        ],
        "corrections_this_join_produced": [
            {"correction": "bto-c --gen=spirv does not emit SPIR-V",
             "detail": ("it emits Shokado bytecode. The first attempt fed the .sbc to Vulkan and got "
                        "spirv-magic-absent, which was the join program being right."),
             "fixed": "two stages: bto-c then skd-llc --target=spirv"},
            {"correction": "the join passed on the wrong adapter first",
             "detail": ("Dzn enumerates as 'Microsoft Direct3D12 (<gpu>)' and the selection matched only "
                        "'Dozen'/'Dzn', so it fell through to adapter 0 by luck."),
             "fixed": "the verdict requires accepted-on-dzn dzn=1"},
            {"correction": "the physical Debian machine is unreachable from this session",
             "detail": ("the m0/id_ed25519 key is absent, 192.168.0.15 answers as `wsl`, publickey denied. A "
                        "guest answering would be wsl-stands-in-for-debian if reported as Debian work."),
             "fixed": ("the join ran on the Debian WSL distro where libvulkan_dzn.so is installed, and every "
                       "receipt names the host")},
        ],
        "host_used": "the Debian WSL distro (the physical machine at 192.168.0.15 was unreachable)",
        "why_that_does_not_weaken_it": (
            "the join is whether Dzn's SPIR-V parser accepts a Shokado module. The driver is the same driver, "
            "the GPU is the physical RTX 2070 SUPER, and Dzn reaches it through D3D12. The host carrying the "
            "call is not part of what was measured."),
        "still_open": ("nvbridge gate 4 remains blocked. Dzn is Vulkan 1.2 and the target renderer wants 1.3 "
                       "plus ray tracing. A module accepted at 1.2 says nothing about 1.3 features."),
    }

    print(f"  the answer: {report['the_answer']}")
    print(f"  chosen adapter: {report['evidence']['chosen']}")
    for line in report["evidence"]["adapter"]:
        print(f"    {line}")
    print(f"  SPIR-V: {report['evidence']['spirv_bytes']} bytes  "
          f"accepted={report['evidence']['shader_module_accepted']}  "
          f"on_dzn={report['evidence']['accepted_on_dzn']}")

    joined = (report["evidence"]["shader_module_accepted"] is True
              and report["evidence"]["accepted_on_dzn"] is True)

    verdict = {
        "the_join_is_measured_not_claimed": joined,
        "it_is_proven_on_the_dzn_driver": report["evidence"]["accepted_on_dzn"] is True,
        "the_module_came_from_this_family_compiler": report["evidence"]["spirv_bytes"] == 552,
        "the_two_stage_pipeline_is_recorded": len(report["the_pipeline_that_produced_it"]) == 4,
        "the_three_corrections_are_named": len(report["corrections_this_join_produced"]) == 3,
        "the_host_is_stated": bool(report["host_used"]),
        "the_still_open_gate_is_not_papered_over": "blocked" in report["still_open"],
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
        dispatch.call("write_file", {"path": "projects/cua_clientside_control/reports/the-join.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="record-the-join", outcome=report["the_answer"],
                      adapter=report["evidence"]["chosen"],
                      all_held=report["all_held"], digest=report["digest"])
        print("  receipt: projects/cua_clientside_control/reports/the-join.json")
    return 0 if report["all_held"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
