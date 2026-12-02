"""Is `test_stale_attestation_is_refused` able to tell that act-attestation-stale exists?

The test asserts `refusal in ("act-attestation-stale", "act-ledger-head-moved")`. Delete the stale
check from a COPY of the package and see whether the test's assertion still passes.
"""
import pathlib
import shutil
import sys

WT = pathlib.Path(r"F:\Documents\systems_orchestration_manager\runlogs\publish\popit-shell-worktree")
SCRATCH = pathlib.Path(r"F:\Documents\systems_orchestration_manager\runlogs\publish\_pr202_scratch")
sys.path.insert(0, str(WT))

# copy the package so import-relative works and the worktree is untouched
for name in ("gutted",):
    shutil.rmtree(SCRATCH / name, ignore_errors=True)
(SCRATCH / "gutted").mkdir(parents=True)
pkgroot = SCRATCH / "gutted" / "cua_devkit"
shutil.copytree(WT / "tools" / "cua_devkit", pkgroot,
                ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache"))
(SCRATCH / "gutted" / "__init__.py").write_text("", encoding="utf-8")

SRC = pkgroot / "dispatch.py"
text = SRC.read_text(encoding="utf-8")
gutted = text.replace(
    '        if got_kit and got_kit != _KIT_DIGEST:\n'
    '            return {"schema": "popit.cua-devkit-attestation/1", "state": "refused",\n'
    '                    "refusal": "act-attestation-stale", "tool": name,\n'
    '                    "expected": _KIT_DIGEST, "got": got_kit}\n',
    '        if False:  # GUTTED: the entire act-attestation-stale branch is gone\n'
    '            pass\n')
assert gutted != text, "gutting failed"
SRC.write_text(gutted, encoding="utf-8")

sys.path.insert(0, str(SCRATCH / "gutted"))
from gutted.cua_devkit.dispatch import Dispatch  # noqa: E402
from gutted.cua_devkit.ledger import Ledger  # noqa: E402

root = SCRATCH / "stale_gutted_root"
shutil.rmtree(root, ignore_errors=True)
root.mkdir(parents=True)
result = Dispatch(root, Ledger(root)).call(
    "write_file", {"path": "x.txt", "content": "hi",
                   "attestation": {"kit_digest": "blake3:old", "ledger_head": ""}})
print("with act-attestation-stale DELETED from dispatch.py:")
print("  refusal =", result.get("refusal"))
print("  the PR's test asserts refusal in ('act-attestation-stale','act-ledger-head-moved')")
print("  -> test result:", "PASS (vacuous)" if result.get("refusal") in
      ("act-attestation-stale", "act-ledger-head-moved") else "FAIL")
print()
print("Also: with an UNSET CUA_DEVKIT_DIGEST (the default), is the stale check reachable at all?")
import importlib  # noqa: E402
mod = importlib.import_module("gutted.cua_devkit.dispatch")
print("  _KIT_DIGEST =", repr(mod._KIT_DIGEST))
print("  a client that sends kit_digest='' or omits it is never refused as stale.")
