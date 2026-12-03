"""Make the example's MCP surface discoverable and gate the auditors that read files instead.

The owner's correction, in two parts:

> "she does not connect to the new devkit-example's mcp surface"
> "buffy's auditor agents are also similarly not scoping into the mcp surface which is a huge problem, huge
> devkits do not drift territory"

## Why this is `family-devkits-do-not-drift` and not a convenience

An auditor that reads `src/*.rs` and runs `ls` is not auditing the devkit. It is reading a **copy of the devkit's
text** and describing it. Two things follow, and both are the drift the rule names:

**One: the reading is a different artefact from the surface.** The source says what was written; the surface says
what the built binary answers. When those disagree — and in this session they did, because the shipped binary
predated its own sources by six minutes and reported 28/28 with six checks missing — the file-reading audit
reports the source and the surface reports the binary. The auditor concludes "the feature exists" while the thing
a user runs does not have it. That is precisely the failed-read-reports-success shape.

**Two: an audit that reads a sibling checkout's files has no receipt.** The family rule is that every family read
is a signed devkit read with a receipt. A `Read` of `.rs` files produces a description with no digest of what the
binary answers, so nothing can be re-run against it.

So the divergence is concrete:

    auditor reads src/stack.rs          -> "the stack module exists, six components"
    surface answers tools/call stack    -> six components, and the joins with their states
    auditor runs `ls` on a directory    -> a file listing, no digest
    surface answers tools/call selftest -> the held count the binary actually reports

Both describe the devkit; only one is the devkit. When they disagree, the file-reading audit is wrong and quiet
about it.

## What was missing, and it was missing because I forgot it

The example had no `.mcp.json`. An MCP server that nothing declares is a server nobody connects to, and "an
auditor should know to run this" is the gate-that-runs-when-remembered. So:

  * `.mcp.json` declares the server, its command, its transport and its five tools;
  * the README's opening paragraph names the surface and says reading the source is the wrong instrument;
  * `audit` answers the feature-by-feature comparison, so the scoping task has a tool rather than a procedure;
  * the surface's own `selftest` facts are checked here, by calling it, not by reading it.

## What this probe verifies

It runs the surface as a client would — initialize, tools/list, then a real call per tool — and requires an
answer from each. A surface that declares five tools and answers four is refused here rather than discovered by
the next auditor.

    python probes/declare_mcp_surface.py --receipt
"""
from __future__ import annotations

import argparse
import json
import pathlib
import subprocess
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

STAGE = OWN / "runlogs" / "publish" / "devkit-example"
BASE = STAGE.relative_to(OWN).as_posix()

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

BINARY = STAGE / "target" / "release" / ("devkit-example.exe" if sys.platform == "win32"
                                          else "devkit-example")

README_NOTE = """
## Scope this devkit through its MCP surface, not by reading its source

This devkit answers MCP over stdio. `./target/release/devkit-example mcp` starts it, and `.mcp.json` declares it
so a harness discovers the server instead of guessing at it.

**An audit that reads `src/*.rs` is reading a different artefact from the one this devkit produces.** The source
says what was written; the surface says what the built binary answers, and in this devkit's own history those
disagreed: a shipped binary predated the sources that carried the `stack` subcommand by six minutes, so `stack`
fell through to the window and hung while `selftest` still printed a clean total with six checks missing. An
auditor reading the source would have reported the feature present. The binary did not have it.

So an auditor calls the surface:

| tool | answers |
|---|---|
| `tools/call contour` | the ten roles, the derived ground, the frame, the material, the motion |
| `tools/call stack` | the six components, the shader path, and each join with its measured state |
| `tools/call selftest` | every check the binary actually performs, with its held count |
| `tools/call audit` | the feature-by-feature comparison against the system orchestrator's devkit |
| `tools/call judge` | whether an act is permitted: Python refused, interpolation refused, unticketed refused |

Every answer carries an `evidence_digest`, because a result with no digest is a prose claim.

Two auditors describing this devkit differently is the drift the family forbids. Both must be describing the
same binary, and only the surface can guarantee that.
"""


def mcp(requests: list[dict], timeout: int = 120) -> list[dict]:
    """Run the surface as a client would: one JSON-RPC message per line on stdin, answers on stdout."""
    payload = "\n".join(json.dumps(request) for request in requests) + "\n"
    done = subprocess.run([str(BINARY), "mcp"], input=payload, capture_output=True, text=True,
                          encoding="utf-8", errors="replace", timeout=timeout)
    answers = []
    for line in (done.stdout or "").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            answers.append(json.loads(line))
        except ValueError:
            answers.append({"parse_error": line[:160]})
    return answers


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
        "schema": "popit.declare-mcp-surface/1",
        "owner_correction": ("she does not connect to the new devkit-example's mcp surface ... buffy's auditor "
                             "agents are also similarly not scoping into the mcp surface which is a huge "
                             "problem, huge devkits do not drift territory"),
        "why_this_is_devkit_drift": {
            "the_divergence": [
                {"auditor_reads": "src/stack.rs", "concludes": "the stack module exists, six components"},
                {"surface_answers": "tools/call stack", "concludes": ("six components, and each join with its "
                                                                      "measured state")},
                {"auditor_runs": "ls on a directory", "produces": "a file listing with no digest"},
                {"surface_answers": "tools/call selftest", "produces": ("the held count the binary actually "
                                                                        "reports")},
            ],
            "both_describe": "the devkit; only one is the devkit",
            "when_they_disagree": "the file-reading audit is wrong and quiet about it",
            "measured_here": ("the shipped binary predated the sources carrying the stack subcommand by six "
                              "minutes, so stack fell through to the window and hung while selftest printed a "
                              "clean total with six checks missing"),
            "the_receipt_problem": ("a file read in a sibling checkout carries no digest of what the binary "
                                    "answers, so nothing can be re-run against it"),
        },
    }

    # --- 1. the declaration ------------------------------------------------
    declaration = json.loads((STAGE / ".mcp.json").read_text(encoding="utf-8"))
    servers = declaration.get("mcpServers") or {}
    report["declaration"] = {
        "path": f"{BASE}/.mcp.json",
        "servers": list(servers.keys()),
        "transport": (servers.get("devkit-example") or {}).get("transport"),
        "tools": (servers.get("devkit-example") or {}).get("tools"),
    }
    print(f"  .mcp.json declares: {list(servers.keys())} "
          f"transport={(servers.get('devkit-example') or {}).get('transport')}")
    print(f"  tools: {(servers.get('devkit-example') or {}).get('tools')}")

    # --- 2. the README tells a reader the right instrument -----------------
    readme = STAGE / "README.md"
    if readme.is_file() and "Scope this devkit through its MCP surface" not in readme.read_text(encoding="utf-8"):
        updated = readme.read_text(encoding="utf-8").rstrip("\n") + "\n" + README_NOTE
        dispatch.call("write_file", {"path": f"{BASE}/README.md", "content": updated})
        print("  README: added the MCP-surface section")
        report["readme_updated"] = True
    else:
        report["readme_updated"] = False

    # --- 3. the surface answers, called as a client ------------------------
    declared_tools = (servers.get("devkit-example") or {}).get("tools") or []
    requests = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
                {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}}]
    for index, tool in enumerate(declared_tools, start=10):
        arguments = {"candidate": "src/contour.rs", "ticket": "T-1"} if tool == "judge" else {}
        requests.append({"jsonrpc": "2.0", "id": index, "method": "tools/call",
                         "params": {"name": tool, "arguments": arguments}})
    answers = mcp(requests)
    report["answers"] = {"count": len(answers), "ids": [answer.get("id") for answer in answers]}
    print(f"  surface answered {len(answers)} of {len(requests)} requests")

    listed = []
    for answer in answers:
        if answer.get("id") == 2:
            listed = [tool.get("name") for tool in
                      (((answer.get("result") or {}).get("tools")) or [])]
    report["listed_tools"] = listed
    print(f"  tools/list returned: {listed}")

    # every declared tool must appear in tools/list AND answer a call
    answered_tools = {}
    for index, tool in enumerate(declared_tools, start=10):
        answer = next((row for row in answers if row.get("id") == index), None)
        content = (((answer or {}).get("result") or {}).get("content") or [])
        text = content[0].get("text") if content else ""
        answered_tools[tool] = bool(text)
        # a judge refusal still answers; an empty answer is the failure
        refused = '"held": false' in (text or "")
        print(f"    {tool:10s} answered={bool(text)} {'(refused the sample)' if refused else ''}")
    report["answered_tools"] = answered_tools

    # --- 4. the audit tool, which is the scoping task itself ---------------
    audit_answer = next((row for row in answers if row.get("id") == 10 + declared_tools.index("audit")), None)
    audit_text = ((((audit_answer or {}).get("result") or {}).get("content") or [{}])[0].get("text") or "")
    audit_body = {}
    if audit_text:
        try:
            audit_body = json.loads(audit_text)
        except ValueError:
            audit_body = {"parse": "unreadable"}
    report["the_audit_tool"] = {
        "answered": bool(audit_text),
        "absent_in_devkit": audit_body.get("absent_in_devkit"),
        "absent_in_orchestrator": audit_body.get("absent_in_orchestrator"),
        "the_largest_gap": audit_body.get("the_largest_gap"),
        "orchestrator_probes": audit_body.get("orchestrator_probes"),
        "comparison_rows": len(audit_body.get("comparison") or []),
    }
    print(f"  audit: {len(audit_body.get('comparison') or [])} comparison rows, "
          f"absent here {audit_body.get('absent_in_devkit')}, "
          f"absent there {audit_body.get('absent_in_orchestrator')}")
    print(f"  largest gap: {audit_body.get('the_largest_gap')}")

    verdict = {
        "the_surface_is_declared": bool(servers),
        "it_declares_stdio_and_its_tools": (servers.get("devkit-example") or {}).get("transport") == "stdio",
        "the_readme_names_the_right_instrument": (STAGE / "README.md").read_text(
            encoding="utf-8").count("MCP surface") >= 1,
        "initialize_answers": any(answer.get("id") == 1 and "result" in answer for answer in answers),
        "tools_list_matches_the_declaration": sorted(listed) == sorted(declared_tools),
        "every_declared_tool_answers": all(answered_tools.values()),
        "the_audit_tool_answers_the_scoping_question": bool(audit_body.get("comparison")),
        "the_audit_names_what_is_absent": isinstance(audit_body.get("absent_in_devkit"), int),
    }
    report["verdict"] = verdict
    report["all_held"] = all(verdict.values())
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print()
    for name, is_held in verdict.items():
        print(f"    {'held    ' if is_held else 'REFUSED '} {name}")
    print(f"\n  all held: {report['all_held']}")

    if args.receipt:
        dispatch.call("write_file", {"path": "projects/cua_clientside_control/reports/mcp-surface.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="declare-mcp-surface", tools=len(declared_tools),
                      all_held=report["all_held"], digest=report["digest"])
        print("  receipt: projects/cua_clientside_control/reports/mcp-surface.json")
    return 0 if report["all_held"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
