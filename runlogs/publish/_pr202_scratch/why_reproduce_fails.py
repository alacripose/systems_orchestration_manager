"""The PR's end-to-end path, step by step, to show why `reproduce` now crashes."""
import pathlib
import sys

WT = pathlib.Path(r"F:\Documents\systems_orchestration_manager\runlogs\publish\popit-shell-worktree")
sys.path.insert(0, str(WT))

from tools.cua_devkit import harness, toolcalls  # noqa: E402

OUT = pathlib.Path(r"F:\Documents\systems_orchestration_manager\runlogs\publish\_pr202_scratch\e2e_repo")
OUT.mkdir(parents=True, exist_ok=True)

frame = """```tool
{"tool": "write_file", "args": {"path": "probe.py", "content": "print('hi')"}}
```"""
parsed = toolcalls.parse(frame)
print("parse(): calls =", parsed["calls"], "refusals =", parsed["refusals"])

turn = harness.kit_turn(frame, OUT)
print("kit_turn():")
for call in turn["calls"]:
    print("   ", call["tool"], "state =", call["state"], "| keys =", sorted(call))
print("   exception detail:", turn["calls"][0].get("detail"))
print()
print("reproduce.py line 267 does: turn['calls'][1]['result']")
print("reproduce.py line 268 does: turn['calls'][2]['result']")
print("but the call dicts here have no 'result' key ->", "'result' in calls[0]:", "result" in turn["calls"][0])
