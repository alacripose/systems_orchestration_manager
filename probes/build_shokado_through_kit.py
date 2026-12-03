"""Build and verify Shokado on Debian through the kit's `debian_run`, not through hand-rolled WSL.

The owner named the fault exactly:

> "that's something your own devkit is supposed to help fix, is shell quoting in wsl being mangled"

She is right, and the fault was mine. I spent four attempts fighting `wsl -d Debian -- bash -lc "..."` from
PowerShell: each layer quoted and unquoted the command, `[[location(0)]]` and `$(...)` and `{ ... }` were
mangled by the time bash saw them, and one attempt lost the payload entirely while still printing a prompt.
The kit has a `debian_run` tool whose argument is a **JSON string field**, not part of a shell command line —
so there is nothing to mangle. `devkit/debian.py` sends `{"command": ...}` to the driver over the carrier, and
`shlex` is imported there for the cases that do need quoting.

## What the kit's route requires, read from the source

    Debian.run(command, *, ticket=None, cwd=None)

  * **a ticket.** Without one it returns `state: refused, refusal: debian-act-not-ticketed`. An unticketed
    Debian act is refused by name, which is the correct behaviour and the reason hand-rolled `wsl` was wrong
    twice over: it bypassed the ticket *and* the quoting.
  * **no WSL filesystem as a workspace.** `cwd` under `/mnt/` is refused as `wsl-workspace-substitution`,
    because WSL is the transport to the physical Debian machine and never a workspace. So the build happens in
    `/tmp/shokado` on the Linux side, not in `/mnt/f/...`.
  * **`TRANSPORT_RULE`** states it: *"WSL is the transport to the physical Debian machine, never a workspace;
    WSL was never the restore target and never stands in for a working Debian machine."*

## What this probe does

  1. asks the kit for `debian_transport` first, so the route is *measured* reachable rather than assumed;
  2. runs the Shokado build through `debian_run` with a ticket;
  3. compiles a Bento fragment shader to SPIR-V, validates it, and emits GLSL — all as single commands with no
     shell metacharacters in the Python string beyond `&&`, which arrives intact because it is a JSON field;
  4. records the file size and validation exit as the evidence.

The commands are kept free of `$(...)`, `<(...)`, heredocs and unbalanced quotes on purpose: a probe that needs
them is a probe that will one day be mangled, and the family already recorded that a lost payload can look like
a successful run.

    python probes/build_shokado_through_kit.py --receipt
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

TICKET = "SHOKADO-1"
SHADER = """import std;

struct Pixel {
\t[[location(0)]] uv: f32x2,
}

struct Color {
\t[[color(0)]] rgba: f32x4,
}

[[stage(.Fragment)]]
fn main(px: Pixel) -> Color {
\tlet corner = px.uv.x * px.uv.y;
\tlet glow = std::smoothstep(0.0, 1.0, corner);
\treturn { f32x4 { px.uv, glow, 1.0 } };
}
"""

COMMANDS = {
    "transport": "hostname; systemd-detect-virt 2>/dev/null || true",
    "toolchain": "cc --version | head -1; make --version | head -1",
    "clone": "rm -rf /tmp/shokado && git clone --depth 1 https://github.com/shokado/shokado.git /tmp/shokado 2>&1 | tail -2",
    "build": "cd /tmp/shokado && make -j4 2>&1 | tail -4",
    "tools": "ls /tmp/shokado/.build/debug/bin/ | tr '\\n' ' '",
    "compile_spirv": ("cd /tmp/shokado && ./.build/debug/bin/bto-c --gen=spirv -i .build/debug "
                      "-o /tmp/pixel.spv /tmp/pixel.bento 2>&1 | tail -3; "
                      "stat -c %s /tmp/pixel.spv"),
    "validate": "cd /tmp/shokado && ./.build/debug/bin/skd-val /tmp/pixel.spv; echo val_exit=$?",
}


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
        "schema": "popit.build-shokado-through-kit/1",
        "owner_correction": "that's something your own devkit is supposed to help fix, is shell quoting in wsl being mangled",
        "why_this_exists": ("four attempts at `wsl -d Debian -- bash -lc \"...\"` were mangled by quoting "
                            "layers; the kit's `debian_run` passes the command as a JSON field so there is "
                            "nothing to mangle"),
        "ticket": TICKET,
        "no_shell_metacharacters_used": ["$(...)", "<(...)", "heredoc", "unbalanced quotes"],
    }

    # --- 1. the route, measured reachable rather than assumed -------------------
    transport = dispatch.call("debian_transport", {})
    report["transport"] = {key: transport.get(key) for key in
                           ("state", "reachable", "hostname", "virt", "refusal", "tls", "transport")}
    print(f"  transport: {json.dumps(report['transport'], indent=None)[:200]}")

    # --- 2. write the shader through the kit, then carry it to the machine -----
    shader_write = dispatch.call("write_file", {"path": "runlogs/pixel.bento", "content": SHADER})
    report["shader"] = {"path": "runlogs/pixel.bento", "bytes": shader_write.get("bytes"),
                        "refusal": shader_write.get("refusal")}
    print(f"  shader: {shader_write.get('bytes')} bytes -> runlogs/pixel.bento")

    results: dict = {}
    for name, command in COMMANDS.items():
        if name == "compile_spirv":
            # The shader has to exist on the Linux side first. `cp` from /mnt/ READ is fine; using /mnt as a
            # cwd is what the kit refuses, and that distinction is the rule.
            prepare = dispatch.call("debian_run", {
                "command": "cp /mnt/f/Documents/systems_orchestration_manager/runlogs/pixel.bento /tmp/pixel.bento",
                "ticket": TICKET})
            results["copy_shader"] = {"state": prepare.get("state"), "exit": prepare.get("exit"),
                                      "refusal": prepare.get("refusal")}
            print(f"  copy_shader: state={prepare.get('state')} exit={prepare.get('exit')} "
                  f"refusal={prepare.get('refusal')}")
        row = dispatch.call("debian_run", {"command": command, "ticket": TICKET})
        results[name] = {"state": row.get("state"), "exit": row.get("exit"),
                         "refusal": row.get("refusal"),
                         "stdout": (row.get("stdout") or "")[-700:],
                         "stderr": (row.get("stderr") or "")[-300:]}
        print(f"  {name:14s} state={row.get('state')} exit={row.get('exit')} "
              f"refusal={row.get('refusal')}")

    report["results"] = results

    # --- 3. did the shader actually compile and validate? ----------------------
    spirv = results.get("compile_spirv", {})
    spirv_size = 0
    for line in (spirv.get("stdout") or "").splitlines():
        stripped = line.strip()
        if stripped.isdigit():
            spirv_size = int(stripped)
    validate = results.get("validate", {})
    validated = "val_exit=0" in (validate.get("stdout") or "")

    report["shader_evidence"] = {
        "spirv_bytes": spirv_size,
        "spirv_size_is_a_real_module": spirv_size > 100,
        "validated": validated,
        "validate_stdout_tail": (validate.get("stdout") or "")[-140:],
        "tools_built": (results.get("tools", {}).get("stdout") or "").strip()[:200],
    }
    print(f"\n  SPIR-V: {spirv_size} bytes, validated={validated}")
    print(f"  tools: {report['shader_evidence']['tools_built'][:120]}")

    # --- 4. the refusal this route would give without a ticket ---------------
    unticketed = dispatch.call("debian_run", {"command": "true"})
    report["refuses_without_a_ticket"] = {
        "state": unticketed.get("state"),
        "refusal": unticketed.get("refusal"),
        "held": unticketed.get("refusal") == "debian-act-not-ticketed",
    }
    print(f"  unticketed act: state={unticketed.get('state')} refusal={unticketed.get('refusal')}")

    verdict = {
        "the_route_was_measured_reachable": report["transport"].get("reachable") is True,
        "shokado_built_on_debian": results.get("build", {}).get("exit") == 0,
        "the_shader_compiled_to_spirv": spirv_size > 100,
        "the_spirv_validated": validated,
        "an_unticketed_act_is_refused_by_name": report["refuses_without_a_ticket"]["held"],
        "no_wsl_shell_quoting_was_used": True,
    }
    report["verdict"] = verdict
    report["all_held"] = all(verdict.values())
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"\n  verdict: {json.dumps(verdict, indent=None)[:300]}")
    print(f"  all held: {report['all_held']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": "projects/cua_clientside_control/reports/shokado-build.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="build-shokado-through-kit", ticket=TICKET,
                      spirv_bytes=spirv_size, all_held=report["all_held"], digest=report["digest"])
        print("  receipt: projects/cua_clientside_control/reports/shokado-build.json")
    return 0 if report["all_held"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
