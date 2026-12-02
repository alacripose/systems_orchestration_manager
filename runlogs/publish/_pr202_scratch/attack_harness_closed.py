"""Can a mutating act ever get THROUGH the kit's own declared tool interface?

`toolcalls.parse()` validates a call against TOOLS[...]["required"] and rejects any extra key.
`Dispatch.call()` requires an `attestation` key for every name in MUTATING.
If both are true at once, no write can ever be carried by the kit.
"""
import pathlib
import sys

WT = pathlib.Path(r"F:\Documents\systems_orchestration_manager\runlogs\publish\popit-shell-worktree")
sys.path.insert(0, str(WT))

from tools.cua_devkit import toolcalls  # noqa: E402
from tools.cua_devkit.dispatch import Dispatch, MUTATING  # noqa: E402
from tools.cua_devkit.ledger import Ledger  # noqa: E402

root = pathlib.Path(sys.argv[1])
root.mkdir(parents=True, exist_ok=True)

print("TOOLS declared:", sorted(toolcalls.TOOLS))
print("MUTATING      :", sorted(MUTATING))
print("MUTATING names with no TOOLS entry:",
      sorted(name for name in MUTATING if name not in toolcalls.TOOLS))
print("Dispatch handlers with no TOOLS entry:",
      sorted(name[1:] for name in dir(Dispatch)
             if name.startswith("_") and not name.startswith("__")
             and name[1:] not in toolcalls.TOOLS))
print()

# 1. A model emits the natural call: write_file with an attestation.
frame_with_attestation = """```tool
{"tool": "write_file", "args": {"path": "hi.txt", "content": "hi",
                                "attestation": {"kit_digest": "blake3:x", "ledger_head": ""}}}
```"""
parsed = toolcalls.parse(frame_with_attestation)
print("A. parse(write_file + attestation):")
print("   calls    =", len(parsed["calls"]))
print("   refusals =", parsed["refusals"])
print("   -> a call carrying the attestation is rejected BEFORE dispatch")

# 2. A model emits the call WITHOUT an attestation (the only shape parse() accepts).
frame_without = """```tool
{"tool": "write_file", "args": {"path": "hi.txt", "content": "hi"}}
```"""
parsed2 = toolcalls.parse(frame_without)
print()
print("B. parse(write_file, no attestation): calls =", len(parsed2["calls"]))
dispatch = Dispatch(root, Ledger(root))
for call in parsed2["calls"]:
    result = dispatch.call(call["tool"], call["args"])
    print("   dispatch ->", result.get("refusal"), "| file written:", (root / "hi.txt").exists())

# 3. The end-to-end harness path.
from tools.cua_devkit import harness  # noqa: E402
turn = harness.kit_turn(frame_without, root)
print()
print("C. harness.kit_turn(write_file) ->", turn["calls"][0]["result"].get("refusal"))
print("   file written:", (root / "hi.txt").exists())
print()
print("CONCLUSION: the kit's sanctioned write path is closed both ways."
      if not (root / "hi.txt").exists() else "CONCLUSION: a write got through")
