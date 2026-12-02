"""Reproduce the exact three-call e2e sequence and show the false 'executed' + KeyError."""
import json
import pathlib
import sys

WT = pathlib.Path(r"F:\Documents\systems_orchestration_manager\runlogs\publish\popit-shell-worktree")
sys.path.insert(0, str(WT))

from tools.cua_devkit import harness  # noqa: E402

ROOT = pathlib.Path(r"F:\Documents\systems_orchestration_manager\runlogs\publish\_pr202_scratch\e2e_root")
import shutil  # noqa: E402
shutil.rmtree(ROOT, ignore_errors=True)
ROOT.mkdir(parents=True)

script = "print('probe ok')\n"
output = (
    "```tool\n"
    '{"tool":"write_file","args":{"path":"artifacts/probe.py","content":'
    + json.dumps(script) + "}}\n```\n"
    "```tool\n"
    '{"tool":"run_script","args":{"path":"artifacts/probe.py"}}\n```\n'
    "```tool\n"
    '{"tool":"read_file","args":{"path":"artifacts/probe_out.txt"}}\n```\n'
)
turn = harness.kit_turn(output, ROOT)
print("RENDERED TURN:")
print(harness.render(turn))
print()
print("call states:", [c["state"] for c in turn["calls"]])
print("probe.py on disk:", (ROOT / "artifacts/probe.py").exists())
for i, call in enumerate(turn["calls"]):
    print(f"  calls[{i}] tool={call['tool']:12s} state={call['state']:9s} has_result={'result' in call}")
print()
print("reproduce.py:267 -> turn['calls'][1]['result']  =", turn["calls"][1]["result"].get("refusal"))
try:
    turn["calls"][2]["result"]
except KeyError as error:
    print("reproduce.py:268 -> turn['calls'][2]['result']  raises KeyError", error,
          "<- the crash in `python -m tools.cua_devkit.reproduce`")
