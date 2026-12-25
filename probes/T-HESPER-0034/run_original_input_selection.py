import os
import pathlib
import sys

ROOT = pathlib.Path("/mnt/f/Documents/systems_orchestration_manager")
PROBE = ROOT / "probes/T-HESPER-0034"
os.chdir(ROOT)
sys.path.insert(0, str(PROBE))
import orig_input_selection as f


def summary(label: str, op: str, payload: dict) -> None:
    role = payload.get("role", "")
    if not isinstance(role, str):
        role = ""
    rule = payload.get("rule", "")
    if not isinstance(rule, str):
        rule = ""
    metric = payload.get("metric", "")
    if not isinstance(metric, str):
        metric = ""
    try:
        candidates = int(payload.get("candidates") or 0)
    except (TypeError, ValueError):
        candidates = 0
    print(f"row {label} ok op {op} role {role} | rule {rule} | metric {metric} | candidates {candidates}")


for line in (PROBE / "cases.txt").read_text().splitlines():
    if not line:
        continue
    label, op, arg1, arg2 = line.split("|", 3)
    shipped = int(arg2) if arg2 else None
    try:
        if op == "load":
            payload = f.load_selection(pathlib.Path(arg1), shipped=shipped)
            summary(label, op, payload)
        elif op == "require":
            if arg1 == "":
                path_arg = None
            elif arg1 == "@EMPTY":
                path_arg = ""
            else:
                path_arg = arg1
            payload = f.require(path_arg, shipped=shipped)
            summary(label, op, payload)
    except f.Refused as error:
        print(f"row {label} refused op {op} code {error.code} detail {error.detail}")
