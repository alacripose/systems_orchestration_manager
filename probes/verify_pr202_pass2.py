"""Verify the second review's findings. If they hold, the interlock is decorative and I must say so.

The review's headline: *"the interlock gates nothing an adversary must get past. It gates a caller who
forgot the third argument."* Three claimed bypasses, each producing a real file:

  1. call `kit_attestation()` — it is exported, takes no arguments, checks nothing;
  2. compute the digest by hand — it is a pure function of readable source files;
  3. set `CUA_DEVKIT_DIGEST` — checked first and returned verbatim.

Plus three regressions the fix pass introduced:

  4. `driver/driver_turn.py` constructs `Dispatch(root)` positionally, so the **production driver**
     refuses every write while `reproduce` reports `held`;
  5. `reproduce.py:267-268` still raises `KeyError: 'result'` for an exception-refused call — the D1 fix
     never touched those lines;
  6. `test_interlock.py`'s `body_of()` looks up `def {name}(` when `name` already had its underscore
     consumed by the regex, so the D4 ratchet can never fail.

Each is measured here, in the branch's own tree, with the branch's own modules. A review is an
instrument too, and this office has been burned by trusting one without re-measuring — but it has been
burned equally by dismissing one. So: measure, then believe what the measurement says.

    python probes/verify_pr202_pass2.py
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

PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()
WORKTREE = OWN / "runlogs" / "publish" / "popit-shell-worktree"

CHECK = r'''import hashlib, importlib, json, os, pathlib, re, sys, tempfile
REPO = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(REPO))
out = {}

# --- 1. is kit_attestation() a free factory with no caller check? ------------------------
disp = importlib.import_module("tools.cua_devkit.dispatch")
led = importlib.import_module("tools.cua_devkit.ledger")
tmp = pathlib.Path(tempfile.mkdtemp())
try:
    att = disp.kit_attestation()
    d = disp.Dispatch(tmp, led.Ledger(tmp), attestation=att)
    r = d.call("write_file", {"path": "bypass1.txt", "content": "x"})
    out["bypass1_factory"] = {"wrote": (tmp / "bypass1.txt").exists(),
                              "refusal": r.get("refusal")}
except Exception as error:
    out["bypass1_factory"] = {"error": f"{type(error).__name__}: {error}"[:160]}

# --- 2. can the digest be computed by hand from public files? ---------------------------
here = pathlib.Path(disp.__file__).resolve().parent
h = hashlib.sha256()
for path in sorted(here.glob("*.py")):
    h.update(path.name.encode("utf-8"))
    h.update(path.read_bytes())
forged = "blake3:" + h.hexdigest()
out["bypass2_forge"] = {
    "forged_equals_kit": forged == disp._effective_digest(),
    "kit_digest": disp._effective_digest()[:24],
    "forged": forged[:24],
}
tmp = pathlib.Path(tempfile.mkdtemp())
d = disp.Dispatch(tmp, led.Ledger(tmp), attestation={"kit_digest": forged})
r = d.call("write_file", {"path": "bypass2.txt", "content": "x"})
out["bypass2_forge"]["wrote"] = (tmp / "bypass2.txt").exists()

# --- 3. does setting CUA_DEVKIT_DIGEST bypass everything? ------------------------------
os.environ["CUA_DEVKIT_DIGEST"] = "blake3:anything-i-like"
disp2 = importlib.reload(disp)
out["bypass3_env"] = {"kit_digest_now": disp2.kit_digest()[:40]}
tmp = pathlib.Path(tempfile.mkdtemp())
d = disp2.Dispatch(tmp, led.Ledger(tmp),
                   attestation={"kit_digest": "blake3:anything-i-like"})
r = d.call("write_file", {"path": "bypass3.txt", "content": "x"})
out["bypass3_env"]["wrote"] = (tmp / "bypass3.txt").exists()
os.environ.pop("CUA_DEVKIT_DIGEST", None)
importlib.reload(disp)

# --- 4. does the driver construct Dispatch without an attestation? ---------------------
driver = REPO / "driver" / "driver_turn.py"
if driver.is_file():
    text = driver.read_text(encoding="utf-8")
    out["driver"] = {
        "constructs_without_attestation": "Dispatch(root)" in text,
        "lines": [line.strip()[:110] for line in text.splitlines()
                  if "Dispatch(" in line],
        "labels_executed": '"state": "executed"' in text,
    }

# --- 5. does reproduce.py still index ["result"] unguarded? ---------------------------
rep = (REPO / "tools" / "cua_devkit" / "reproduce.py").read_text(encoding="utf-8")
out["reproduce"] = {
    "line_268": [line.strip()[:110] for line in rep.splitlines()
                 if '["result"]' in line],
    "unguarded": '["calls"][2]["result"]' in rep,
}

# --- 6. is the D4 ratchet's body_of broken? ------------------------------------------
tests = (REPO / "tools" / "cua_devkit" / "test_interlock.py").read_text(encoding="utf-8")
out["test_body_of"] = {
    "looks_for": 'def {name}(' if False else ('    def {name}(' if False else None),
    "uses_underscore_prefix": 'def _{name}(' in tests,
    "regex_consumes_underscore": r'def _([a-z_]+)' in tests,
}
# Measure it: does find() locate the real handler?
handler = "    def _write_file("
out["test_body_of"]["find_with_leading_underscore"] = rep.find(handler)
out["test_body_of"]["find_without"] = (REPO / "tools" / "cua_devkit" /
                                       "dispatch.py").read_text(encoding="utf-8").find(
    "    def write_file(")
out["test_body_of"]["can_find_handler"] = out["test_body_of"]["find_without"] >= 0

# --- 7. duplicate guard blocks -------------------------------------------------------
src = (REPO / "tools" / "cua_devkit" / "dispatch.py").read_text(encoding="utf-8")
out["duplicate_guard"] = src.count("act-mutating-tool-unknown")

# --- 8. how many writers does the scan actually find? --------------------------------
lines = src.splitlines()
def body_of(name):
    start = src.find(f"    def _{name}(")
    if start < 0:
        return ""
    rest = src[start + 10:]
    ends = [m.start() for m in re.finditer(r"\n    def ", rest)]
    return rest[:min(ends)] if ends else rest
names = set(re.findall(r"\n    def _([a-z_]+)\(", src))
writers = sorted(n for n in names if re.search(r"self\.ledger\.record\(", body_of(n)))
out["writers_found_with_correct_scan"] = writers

print("CHECK_JSON:" + json.dumps(out))
'''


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

    script = WORKTREE / "_verify_pass2.py"
    script.write_text(CHECK, encoding="utf-8")
    proc = subprocess.run([sys.executable, str(script)], cwd=str(WORKTREE), capture_output=True,
                          text=True, encoding="utf-8", errors="replace", timeout=400)
    script.unlink(missing_ok=True)
    measured: dict = {}
    for line in (proc.stdout or "").splitlines():
        if line.startswith("CHECK_JSON:"):
            try:
                measured = json.loads(line[len("CHECK_JSON:"):])
            except ValueError:
                measured = {}
    readable = bool(measured)

    report = {"schema": "popit.verify-pr202-pass2/1", "readable": readable,
              "measured": measured,
              "stderr": "" if readable else ((proc.stdout or "") + (proc.stderr or ""))[-700:]}

    m = measured
    report["verdict"] = {
        "N_bypass1_factory_writes": (m.get("bypass1_factory") or {}).get("wrote") is True,
        "N_bypass2_forge_matches": (m.get("bypass2_forge") or {}).get(
            "forged_equals_kit") is True,
        "N_bypass2_writes": (m.get("bypass2_forge") or {}).get("wrote") is True,
        "N_bypass3_env_writes": (m.get("bypass3_env") or {}).get("wrote") is True,
        "N_driver_has_no_attestation": (m.get("driver") or {}).get(
            "constructs_without_attestation") is True,
        "N_reproduce_still_unguarded": (m.get("reproduce") or {}).get("unguarded") is True,
        "N_test_cannot_find_handler": (m.get("test_body_of") or {}).get(
            "can_find_handler") is False,
        "N_duplicate_guard_blocks": m.get("duplicate_guard"),
        "writers_found": m.get("writers_found_with_correct_scan"),
    }
    report["interlock_is_decorative"] = any(
        report["verdict"][key] for key in
        ("N_bypass1_factory_writes", "N_bypass2_forge_matches", "N_bypass3_env_writes"))
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"  readable: {readable}")
    if not readable:
        print(f"    {report['stderr'][:400]}")
    print(f"\n  bypass 1 (call kit_attestation()): "
          f"writes={(m.get('bypass1_factory') or {}).get('wrote')}")
    print(f"  bypass 2 (forge the digest by hand): "
          f"matches={(m.get('bypass2_forge') or {}).get('forged_equals_kit')} "
          f"writes={(m.get('bypass2_forge') or {}).get('wrote')}")
    print(f"  bypass 3 (set CUA_DEVKIT_DIGEST): "
          f"writes={(m.get('bypass3_env') or {}).get('wrote')}")
    print(f"\n  driver constructs Dispatch(root) with no attestation: "
          f"{(m.get('driver') or {}).get('constructs_without_attestation')}")
    print(f"    {(m.get('driver') or {}).get('lines')}")
    print(f"  reproduce still indexes ['result']: {(m.get('reproduce') or {}).get('unguarded')}")
    print(f"    {(m.get('reproduce') or {}).get('line_268')}")
    print(f"  D4 test cannot find the handler: "
          f"{(m.get('test_body_of') or {}).get('can_find_handler') is False}")
    print(f"  duplicate guard blocks: {m.get('duplicate_guard')}")
    print(f"  writers a correct scan finds: {m.get('writers_found_with_correct_scan')}")
    print(f"\n  INTERLOCK IS DECORATIVE: {report['interlock_is_decorative']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/verify-pr202-pass2.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="verify-pr202-pass2",
                      decorative=report["interlock_is_decorative"],
                      digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'verify-pr202-pass2.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
