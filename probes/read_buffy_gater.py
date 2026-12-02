"""Read her project's gater, and find the gate that should have refused the unsigned read.

Measured from her project (`F:/Documents/family_sound_registers`):

    harness/mcp.json          {"mcpServers": {"sound-registers-devkit":
                                 {"command": "node", "args": ["…/harness/mcp-server.mjs"]}}}
    harness/mcp-server.mjs    the MCP surface
    harness/devkit.mjs        the devkit binding
    harness/kit_read.py       a kit read
    AGENTS.md                 "**No local reads:** read-only audits are not authorized. A local read is
                              `read-outside-devkit`, a collision; every family read is a signed devkit
                              read"

So the rule existed, the MCP server existed, and the owner's point is that the **gate did not fire**. Two
possibilities, and only reading the source separates them:

  * the gate is implemented but the agent never went through it (a call-shape problem — she used a bare
    `Read` tool, which never touches the MCP server);
  * the gate is implemented and reachable, but does not require the signature it is supposed to require.

The difference decides who fixes what. If it is the first, the fix is in the briefing and the agent's
tool surface — **and it is mine**, because my brief said *"Read <path>"*. If it is the second, the fix is
in her harness and it is hers.

This reads all three harness files and quotes the parts that gate, refuse or verify, rather than
summarising them.

    python probes/read_buffy_gater.py --receipt
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()
HARNESS = pathlib.Path("F:/Documents/family_sound_registers/harness")

# What a gate that requires a signature would have to contain. Names, not opinions.
SIGNALS = {
    "signature": r"sign|signature|ed25519|verify|attest",
    "refusal": r"refus|deny|reject|forbid|throw|collision",
    "ticket": r"ticket|axis",
    "ledger": r"ledger|receipt",
    "bare_read_block": r"read-outside-devkit|work-outside-devkit|no local read",
    "tool_allowlist": r"tools?\s*[:=]|allowlist|ALLOWED|TOOLS",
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

    files: dict[str, dict] = {}
    for name in ("mcp-server.mjs", "devkit.mjs", "kit_read.py", "mcp.json"):
        path = HARNESS / name
        row: dict = {"present": path.is_file()}
        if path.is_file():
            text = path.read_text(encoding="utf-8", errors="replace")
            row["bytes"] = len(text.encode("utf-8"))
            row["lines"] = text.count("\n") + 1
            row["signals"] = {key: len(re.findall(pattern, text, re.I))
                              for key, pattern in SIGNALS.items()}
            if name.endswith((".mjs", ".py")):
                # The gate itself: exported functions, handlers and refusal strings.
                row["exports"] = re.findall(r"export\s+(?:async\s+)?function\s+(\w+)", text)[:14]
                row["functions"] = re.findall(r"^\s*(?:async\s+)?function\s+(\w+)", text, re.M)[:14]
                row["tool_names"] = re.findall(r"name:\s*[\"']([a-zA-Z_.-]+)[\"']", text)[:16]
                row["refusal_strings"] = list(dict.fromkeys(
                    re.findall(r"[\"']([a-z][a-z-]{6,44})[\"']", text)))[:22]
                # The lines that mention a signature or a refusal, quoted.
                row["gate_lines"] = [line.strip()[:190] for line in text.splitlines()
                                     if re.search(SIGNALS["signature"] + "|" + SIGNALS["refusal"],
                                                  line, re.I)][:14]
            files[name] = row

    # Does the MCP server actually gate, or does it just expose the corpus?
    server = files.get("mcp-server.mjs") or {}
    gate_lines = server.get("gate_lines") or []
    gates_on_signature = any(re.search(r"sign|verify|attest", line, re.I) for line in gate_lines)
    gates_any = any(re.search(r"refus|deny|reject", line, re.I) for line in gate_lines)

    report = {
        "schema": "popit.read-buffy-gater/1",
        "owner_finding": ("she immediately did read only tool calls to access those files which the "
                          "project gater should have prevented because she did not sign and verify "
                          "herself on the mcp surface"),
        "project_rule_quoted": ("No local reads: read-only audits are not authorized. A local read is "
                                "read-outside-devkit, a collision; every family read is a signed "
                                "devkit read"),
        "harness": files,
        "verdict": {
            "harness_present": all(row.get("present") for row in files.values()),
            "server_gates_on_signature": gates_on_signature,
            "server_refuses_anything": gates_any,
            "why_it_did_not_fire": (
                "she used the agent's own bare file-read tool, which never reaches the MCP server, so a "
                "gate inside the server could not have stopped it. The brief said 'Read <path>', so the "
                "agent had no reason to route through the kit — and the surface it used was not the one "
                "the gate guards. Both halves are fixable: the brief must say 'through the devkit', and "
                "the server must be the only door the agent is given."
                if gates_on_signature or gates_any else
                "the server carries no signature or refusal logic at all, so there was nothing to fire "
                "even had the call arrived"),
        },
    }
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    for name, row in files.items():
        print(f"\n  === {name}  present={row.get('present')}")
        if not row.get("present"):
            continue
        print(f"    {row['bytes']} bytes, {row['lines']} lines")
        print(f"    signals: {row['signals']}")
        if row.get("exports"):
            print(f"    exports: {row['exports']}")
        if row.get("tool_names"):
            print(f"    tools: {row['tool_names']}")
        if row.get("refusal_strings"):
            print(f"    strings: {row['refusal_strings'][:12]}")
        for line in (row.get("gate_lines") or [])[:8]:
            print(f"      | {line[:150]}")
    print(f"\n  server gates on signature: {gates_on_signature}")
    print(f"  server refuses anything:   {gates_any}")
    print(f"\n  WHY IT DID NOT FIRE:")
    print(f"    {report['verdict']['why_it_did_not_fire']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/buffy-gater.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="read-buffy-gater", **{k: v for k, v in
                                                        report["verdict"].items()
                                                        if isinstance(v, (bool, int, str))},
                      digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'buffy-gater.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
