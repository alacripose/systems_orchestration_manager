"""Verify the three review findings that block PR #202, and record which ones are real.

The adversarial review reported six defects. Three of them are merge blockers, and a blocker is a claim
that deserves its own measurement: a review is an instrument too, and this office has already learned
that trusting an instrument's verdict without re-measuring it is how a false pass gets recorded.

What is checked here, each independently:

  * **D1 — the branch breaks `python -m tools.cua_devkit.reproduce`.** Already confirmed by hand:
    the branch raises `KeyError: 'result'` at `reproduce.py:268`, `main` prints `"state": "held"`.
    This probe reproduces both sides through the kit's own carrier so the record is not a transcript
    of my terminal.
  * **D2 — no call shape passes both `parse()` and `_attest()`.** The claim is that
    `toolcalls.parse()` rejects an `attestation` key ("does not accept ['attestation']") and that
    `Dispatch` refuses the same call without it. If true, `write_file` is unusable both ways.
  * **D3 — the stale check is vacuous.** The claim is that `{"x": 1}` — a non-empty dict with neither
    `kit_digest` nor `ledger_head` — is accepted as an attestation and the file is written, because
    `_KIT_DIGEST` defaults to `""` and the comparison short-circuits on a falsy `got_kit`.

The verification runs **inside the branch's worktree**, importing the branch's own modules, so it
measures the pushed bytes rather than the office's pinned kit.

    python probes/verify_pr202_findings.py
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

VERIFY = r'''"""Measure the three claims inside the branch's own tree."""
import importlib
import json
import pathlib
import sys
import tempfile

REPO = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(REPO))

toolcalls = importlib.import_module("tools.cua_devkit.toolcalls")
dispatch_module = importlib.import_module("tools.cua_devkit.dispatch")
ledger_module = importlib.import_module("tools.cua_devkit.ledger")

out = {}

# --- D2: can any call shape pass parse() AND satisfy _attest()? --------------------------
with_attestation = {"tool": "write_file",
                    "args": {"path": "d2.txt", "content": "hi",
                             "attestation": {"kit_digest": "blake3:x", "ledger_head": ""}}}
without = {"tool": "write_file", "args": {"path": "d2.txt", "content": "hi"}}

for label, envelope in (("with_attestation", with_attestation), ("without_attestation", without)):
    try:
        parsed = toolcalls.parse(envelope)
        calls = parsed.get("calls") if isinstance(parsed, dict) else parsed
        refusal = parsed.get("refusal") if isinstance(parsed, dict) else None
        out[f"parse_{label}"] = {"calls": len(calls or []), "refusal": refusal}
    except Exception as error:
        out[f"parse_{label}"] = {"error": f"{type(error).__name__}: {error}"[:300]}

# Then run the parsed (no-attestation) call through Dispatch and see if a file appears.
tmp = pathlib.Path(tempfile.mkdtemp())
d = dispatch_module.Dispatch(tmp, ledger_module.Ledger(tmp))
res = d.call("write_file", {"path": "d2.txt", "content": "hi"})
out["dispatch_without_attestation"] = {"refusal": res.get("refusal"),
                                       "state": res.get("state"),
                                       "file_written": (tmp / "d2.txt").exists()}

# --- D3: is a non-empty dict with neither field accepted? --------------------------------
out["kit_digest_env"] = __import__("os").environ.get("CUA_DEVKIT_DIGEST")
out["KIT_DIGEST_module_value"] = getattr(dispatch_module, "_KIT_DIGEST", "<absent>")

probes = {
    "empty_dict": {},
    "junk_dict": {"x": 1},
    "only_ledger_head": {"ledger_head": ""},
    "empty_kit_digest": {"kit_digest": ""},
    "none_kit_digest": {"kit_digest": None},
}
for label, attestation in probes.items():
    tmp = pathlib.Path(tempfile.mkdtemp())
    d = dispatch_module.Dispatch(tmp, ledger_module.Ledger(tmp))
    res = d.call("write_file", {"path": "d3.txt", "content": "hi",
                                "attestation": attestation})
    out[f"attest_{label}"] = {"refusal": res.get("refusal"),
                              "file_written": (tmp / "d3.txt").exists()}

# --- D4: do handlers that write to the ledger sit outside MUTATING? ---------------------
MUTATING = getattr(dispatch_module, "MUTATING", frozenset())
out["MUTATING"] = sorted(MUTATING)
# Which handlers reach a ledger write, by reading the source.
import inspect
source = inspect.getsource(dispatch_module)
handlers = []
for line in source.splitlines():
    stripped = line.strip()
    if stripped.startswith("def _") and "(self" in stripped:
        handlers.append(stripped.split("def ")[1].split("(")[0][1:])
writes = []
lines = source.splitlines()
for index, line in enumerate(lines):
    if stripped_def := (line.strip().startswith("def _") and "(self" in line):
        name = line.strip().split("def ")[1].split("(")[0][1:]
        body = "\n".join(lines[index:index + 60])
        if "ledger.record(" in body:
            writes.append(name)
out["handlers_that_write_ledger"] = sorted(writes)
out["writers_not_in_MUTATING"] = sorted(set(writes) - set(MUTATING))
out["mutating_unknown_refusal_present"] = "act-mutating-tool-unknown" in source

print(json.dumps(out, indent=2, default=str))
'''


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--receipt", action="store_true")
    args = parser.parse_args(argv[1:])

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    findings: dict = {"schema": "popit.pr202-findings-verified/1", "branch_head": ""}

    # D1, both sides, through subprocess so the claim is measured rather than related.
    def reproduce(ref: str) -> dict:
        subprocess.run(["git", "checkout", "-q", ref], cwd=str(WORKTREE), capture_output=True,
                       timeout=120)
        proc = subprocess.run([sys.executable, "-m", "tools.cua_devkit.reproduce"],
                              cwd=str(WORKTREE), capture_output=True, text=True,
                              encoding="utf-8", errors="replace", timeout=300)
        tail = ((proc.stdout or "") + (proc.stderr or ""))[-500:]
        return {"ref": ref, "exit": proc.returncode, "held": '"state": "held"' in tail,
                "tail": tail}

    findings["d1"] = {"on_main": reproduce("main"),
                      "on_branch": reproduce("fix/ledger-record-lock")}
    head = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=str(WORKTREE),
                          capture_output=True, text=True, timeout=120)
    findings["branch_head"] = (head.stdout or "").strip()
    findings["d1"]["is_regression"] = (findings["d1"]["on_main"]["exit"] == 0
                                       and findings["d1"]["on_branch"]["exit"] != 0)

    # D2/D3/D4 measured inside the branch's tree, importing the branch's modules.
    script = WORKTREE / "_verify_pr202.py"
    script.write_text(VERIFY, encoding="utf-8")
    proc = subprocess.run([sys.executable, str(script)], cwd=str(WORKTREE), capture_output=True,
                          text=True, encoding="utf-8", errors="replace", timeout=300)
    script.unlink(missing_ok=True)
    try:
        measured = json.loads(proc.stdout or "{}")
    except ValueError:
        measured = {"error": (proc.stdout or "")[-400:] + (proc.stderr or "")[-400:]}
    findings["measured"] = measured

    # Verdicts, each a yes/no from the measurement rather than from the review.
    m = measured
    findings["verdict"] = {
        "D1_ci_regression": findings["d1"]["is_regression"],
        "D2_no_call_shape_works": (
            (m.get("parse_with_attestation") or {}).get("calls", 1) == 0
            and (m.get("parse_without_attestation") or {}).get("calls", 0) == 1
            and (m.get("dispatch_without_attestation") or {}).get("refusal") == "act-unattested"),
        "D3_junk_dict_writes": (m.get("attest_junk_dict") or {}).get("file_written") is True,
        "D3_empty_kit_digest_writes": (m.get("attest_empty_kit_digest") or {}).get(
            "file_written") is True,
        "D4_writers_outside_MUTATING": len(m.get("writers_not_in_MUTATING") or []),
        "D4_unknown_refusal_missing": not m.get("mutating_unknown_refusal_present", True),
    }
    findings["digest"] = digest({k: v for k, v in findings.items() if k != "digest"})

    print(f"  branch head: {findings['branch_head']}")
    print(f"\n  D1 CI regression: {findings['verdict']['D1_ci_regression']}")
    print(f"    main   exit={findings['d1']['on_main']['exit']} "
          f"held={findings['d1']['on_main']['held']}")
    print(f"    branch exit={findings['d1']['on_branch']['exit']} "
          f"held={findings['d1']['on_branch']['held']}")
    print(f"\n  D2 no call shape works: {findings['verdict']['D2_no_call_shape_works']}")
    print(f"    parse with attestation   : {m.get('parse_with_attestation')}")
    print(f"    parse without attestation: {m.get('parse_without_attestation')}")
    print(f"    dispatch without         : {m.get('dispatch_without_attestation')}")
    print(f"\n  D3 junk dict writes a file: {findings['verdict']['D3_junk_dict_writes']}")
    for label in ("empty_dict", "junk_dict", "only_ledger_head", "empty_kit_digest",
                  "none_kit_digest"):
        row = m.get(f"attest_{label}") or {}
        print(f"    {label:18s} refusal={row.get('refusal')!s:24s} "
              f"written={row.get('file_written')}")
    print(f"    KIT_DIGEST module value: {m.get('KIT_DIGEST_module_value')!r} "
          f"env={m.get('kit_digest_env')!r}")
    print(f"\n  D4 writers outside MUTATING ({findings['verdict']['D4_writers_outside_MUTATING']}): "
          f"{m.get('writers_not_in_MUTATING')}")
    print(f"    act-mutating-tool-unknown present: "
          f"{m.get('mutating_unknown_refusal_present')}")
    print(f"\n  digest: {findings['digest']}")

    if args.receipt:
        ledger = Ledger(OWN)
        dispatch = Dispatch(OWN, ledger)
        dispatch.call("write_file", {"path": f"{BASE}/reports/pr202-findings-verified.json",
                                     "content": json.dumps(findings, indent=2) + "\n"})
        ledger.record("act", code="verify-pr202-findings",
                      d1=findings["verdict"]["D1_ci_regression"],
                      d3=findings["verdict"]["D3_junk_dict_writes"],
                      digest=findings["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'pr202-findings-verified.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
