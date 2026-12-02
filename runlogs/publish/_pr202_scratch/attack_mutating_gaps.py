"""Which mutating acts slip past _attest, and which refusal codes the PR claims but never raises?"""
import pathlib
import sys

WT = pathlib.Path(r"F:\Documents\systems_orchestration_manager\runlogs\publish\popit-shell-worktree")
sys.path.insert(0, str(WT))

from tools.cua_devkit import dispatch as m  # noqa: E402
from tools.cua_devkit.dispatch import Dispatch, MUTATING  # noqa: E402
from tools.cua_devkit.ledger import Ledger  # noqa: E402

root = pathlib.Path(sys.argv[1])
import shutil  # noqa: E402
shutil.rmtree(root, ignore_errors=True)
root.mkdir(parents=True)

handlers = sorted(n[1:] for n in dir(Dispatch) if n.startswith("_") and not n.startswith("__")
                  and callable(getattr(Dispatch, n, None)))
print("every handler on Dispatch:", handlers)
print()

# Handlers that WRITE (call self.ledger.record or self.debian.*) but are not in MUTATING.
dispatch = Dispatch(root, Ledger(root))
writers = []
for name in handlers:
    target = getattr(Dispatch, f"_{name}")
    try:
        src = __import__("inspect").getsource(target)
    except OSError:
        continue
    if any(token in src for token in ("ledger.record", "bring_forward", "autology",
                                      "learn_from_civilian", "self.debian.")):
        writers.append(name)
print("handlers that reach a ledger write:", writers)
print("...of those, in MUTATING      :", sorted(set(writers) & MUTATING))
print("...of those, NOT in MUTATING  :", sorted(set(writers) - MUTATING))
print()

# Prove an unlisted writer actually writes with no attestation.
before = len(Ledger(root).rows())
result = dispatch.call("kit_autology", {})
after = len(Ledger(root).rows())
print(f"dispatch.call('kit_autology', {{}}) with NO attestation -> state={result.get('state')}")
print(f"   rows before={before} after={after}  -> wrote without an attestation: {after > before}")
print()

before = len(Ledger(root).rows())
result = dispatch.call("civilian_learn", {"store": str(root / 'nope.jsonl')})
after = len(Ledger(root).rows())
print(f"dispatch.call('civilian_learn', ...) with NO attestation -> state={result.get('state')}")
print(f"   rows before={before} after={after}  -> wrote without an attestation: {after > before}")
print()

# Claimed refusal codes vs codes the module can actually emit.
claimed = ["act-unattested", "act-attestation-stale", "act-ledger-head-moved",
           "act-mutating-tool-unknown"]
source = pathlib.Path(m.__file__).read_text(encoding="utf-8")
for code in claimed:
    print(f"claimed refusal {code:28s} appears in dispatch.py: {code in source}")
print()
print("_KIT_DIGEST:", repr(m._KIT_DIGEST))
