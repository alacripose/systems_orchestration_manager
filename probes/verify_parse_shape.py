"""Test the two claims about `toolcalls.parse()` with the **correct** call shape.

The first attempt at this passed an envelope dict to `parse()`, which takes the model's fenced output
**text** and returns a dict. The script therefore died and every field came back `None` — a total
instrument failure that, read carelessly, looks exactly like "the defect is not there". That is the
fourth time this session an instrument's silence has had to be distinguished from a genuine negative,
so it is checked here explicitly.

The claim under test (review finding D2):

  * `parse()` accepts a `write_file` call **only** without an `attestation` key, because
    `toolcalls.TOOLS` declares an exact `required` set and `parse()` rejects extra keys;
  * `Dispatch` refuses that same call with `act-unattested`.

If both are true there is no call shape that both parses and satisfies the interlock, which would make
every mutating act unreachable through the kit's declared interface.

    python probes/verify_parse_shape.py
"""
from __future__ import annotations

import argparse
import json
import pathlib
import subprocess
import sys
import tempfile

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()
WORKTREE = OWN / "runlogs" / "publish" / "popit-shell-worktree"

PROBE = r'''import importlib, json, pathlib, sys, tempfile
REPO = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(REPO))
toolcalls = importlib.import_module("tools.cua_devkit.toolcalls")
disp = importlib.import_module("tools.cua_devkit.dispatch")
ledger_mod = importlib.import_module("tools.cua_devkit.ledger")

def envelope(args: dict) -> str:
    return ('```tool\n' + json.dumps({"tool": "write_file", "args": args}) + '\n```')

out = {}
for label, args in (
    ("plain", {"path": "a.txt", "content": "hi"}),
    ("with_attestation", {"path": "a.txt", "content": "hi",
                          "attestation": {"kit_digest": "blake3:x", "ledger_head": ""}}),
):
    parsed = toolcalls.parse(envelope(args))
    out[label] = {"calls": len(parsed.get("calls") or []),
                  "refusal": parsed.get("refusal"),
                  "keys": sorted((parsed.get("calls") or [{}])[0].get("args", {}).keys())
                  if parsed.get("calls") else []}

# What Dispatch does with the shape that DID parse.
tmp = pathlib.Path(tempfile.mkdtemp())
d = disp.Dispatch(tmp, ledger_mod.Ledger(tmp))
res = d.call("write_file", {"path": "a.txt", "content": "hi"})
out["dispatch_plain"] = {"refusal": res.get("refusal"),
                         "state": res.get("state"),
                         "written": (tmp / "a.txt").exists()}
out["MUTATING"] = sorted(getattr(disp, "MUTATING", []))
out["has_unknown_code"] = "act-mutating-tool-unknown" in inspect_source(disp) if False else \
    "act-mutating-tool-unknown" in open(REPO / "tools/cua_devkit/dispatch.py", encoding="utf-8").read()
print("PROBE_JSON:" + json.dumps(out))
'''


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--receipt", action="store_true")
    args = parser.parse_args(argv[1:])

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    script = WORKTREE / "_parse_shape.py"
    script.write_text(PROBE, encoding="utf-8")
    proc = subprocess.run([sys.executable, str(script)], cwd=str(WORKTREE), capture_output=True,
                          text=True, encoding="utf-8", errors="replace", timeout=300)
    script.unlink(missing_ok=True)

    marker = "PROBE_JSON:"
    measured: dict = {}
    for line in (proc.stdout or "").splitlines():
        if line.startswith(marker):
            try:
                measured = json.loads(line[len(marker):])
            except ValueError:
                measured = {}
    # Silence must be reported as silence, not read as a pass.
    readable = bool(measured)

    finding = {
        "schema": "popit.parse-shape/1",
        "readable": readable,
        "stderr_tail": (proc.stderr or "")[-400:] if not readable else "",
        "measured": measured,
        "verdict": {
            "plain_call_parses": (measured.get("plain") or {}).get("calls") == 1,
            "attestation_call_rejected": (measured.get("with_attestation") or {}).get(
                "calls") == 0,
            "dispatch_refuses_plain": (measured.get("dispatch_plain") or {}).get(
                "refusal") == "act-unattested",
            "no_shape_satisfies_both": (
                (measured.get("with_attestation") or {}).get("calls") == 0
                and (measured.get("dispatch_plain") or {}).get("refusal") == "act-unattested"),
            "unknown_refusal_implemented": measured.get("has_unknown_code"),
            "MUTATING": measured.get("MUTATING"),
        },
    }
    finding["digest"] = digest({k: v for k, v in finding.items() if k != "digest"})

    print(f"  readable: {readable}")
    if not readable:
        print(f"  stderr: {finding['stderr_tail'][:300]}")
    print(f"  plain call parses: {(measured.get('plain'))}")
    print(f"  with attestation : {(measured.get('with_attestation'))}")
    print(f"  dispatch plain   : {(measured.get('dispatch_plain'))}")
    print(f"  MUTATING         : {measured.get('MUTATING')}")
    print(f"  unknown refusal implemented: {measured.get('has_unknown_code')}")
    print(f"\n  no call shape satisfies both: "
          f"{finding['verdict']['no_shape_satisfies_both']}")
    print(f"  digest: {finding['digest']}")

    if args.receipt:
        ledger = Ledger(OWN)
        dispatch = Dispatch(OWN, ledger)
        dispatch.call("write_file", {"path": f"{BASE}/reports/parse-shape.json",
                                     "content": json.dumps(finding, indent=2) + "\n"})
        ledger.record("act", code="parse-shape", readable=readable,
                      blocked=finding["verdict"]["no_shape_satisfies_both"],
                      digest=finding["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'parse-shape.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
