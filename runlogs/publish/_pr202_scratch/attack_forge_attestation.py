"""Forge an attestation and push a mutating act through Dispatch.call."""
import json
import os
import pathlib
import sys

WT = pathlib.Path(r"F:\Documents\systems_orchestration_manager\runlogs\publish\popit-shell-worktree")
sys.path.insert(0, str(WT))

from blake3 import blake3  # noqa: E402
from tools.cua_devkit import dispatch as dispatch_module  # noqa: E402
from tools.cua_devkit.dispatch import Dispatch  # noqa: E402
from tools.cua_devkit.ledger import Ledger  # noqa: E402

root = pathlib.Path(sys.argv[1])
if root.exists():
    import shutil
    shutil.rmtree(root)
root.mkdir(parents=True)

print("CUA_DEVKIT_DIGEST in env:", repr(os.environ.get("CUA_DEVKIT_DIGEST")))
print("_KIT_DIGEST module value :", repr(dispatch_module._KIT_DIGEST))
print()

dispatch = Dispatch(root, Ledger(root))

cases = {
    "empty dict": {},
    "some unrelated key": {"x": 1},
    "only ledger_head of empty ledger": {"ledger_head": ""},
    "fabricated digest of the kit files": {
        "kit_digest": "blake3:" + blake3(pathlib.Path(dispatch_module.__file__).read_bytes()).hexdigest(),
        "ledger_head": "",
    },
    "kit_digest blank string": {"kit_digest": ""},
    "kit_digest null": {"kit_digest": None},
}

for label, attestation in cases.items():
    target = root / f"{label.replace(' ', '_')}.txt"
    result = dispatch.call("write_file", {"path": target.name, "content": "WRITTEN",
                                          "attestation": attestation})
    print(f"{label:38s} -> refusal={result.get('refusal')!r:28s} written={target.exists()}")
    if target.exists():
        print(f"{'':38s}    file content: {target.read_text()!r}")

print()
# And the same for a tool with no handler at all.
for name in ("landing_publish", "store_refresh", "ledger_record"):
    try:
        result = dispatch.call(name, {"x": 1, "attestation": {"x": 1}})
        print(f"{name:22s} with forged attestation -> {result if not isinstance(result, dict) else result.get('refusal') or result}")
    except BaseException as error:
        print(f"{name:22s} with forged attestation -> raised {type(error).__name__}: {error}")
    try:
        result = dispatch.call(name, {"x": 1})
        print(f"{name:22s} with NO attestation    -> refusal={result.get('refusal')}")
    except BaseException as error:
        print(f"{name:22s} with NO attestation    -> raised {type(error).__name__}: {error}")
