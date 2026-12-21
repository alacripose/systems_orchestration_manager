#!/usr/bin/env python3
"""Run the live family prose writer and the pinned prose gate for T-BUFFY-0020."""
import importlib.util
import json
import pathlib
import sys

LIVE = pathlib.Path("/mnt/f/Documents/prose-fundamentals/tools/family_prose_gate.py")
PIN = pathlib.Path("/mnt/f/Documents/systems_orchestration_manager/probes/2026-12-15-ruan-doc-audit/prose_gate_at_pin/family_prose_gate.py")


def load(path, name):
    sys.path.insert(0, str(path.parent))
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    mode = sys.argv[1]
    target = sys.argv[2]
    if mode == "rewrite":
        module = load(LIVE, "live_family_prose_gate")
        text = pathlib.Path(target).read_text(encoding="utf-8")
        result = module.rewrite(text)
        print(json.dumps({"tool": str(LIVE), "changed": result["changed"], "after": result["after"]}, ensure_ascii=False))
        return 0
    if mode == "gate":
        module = load(PIN, "pinned_family_prose_gate")
        row = module.scan_project(pathlib.Path(target), 1, tracked_only=False)
        print(json.dumps({"tool": str(PIN), "result": row}, ensure_ascii=False, sort_keys=True))
        return 0 if row.get("state") == "pass" and row.get("findings") == 0 else 1
    raise SystemExit(2)


if __name__ == "__main__":
    raise SystemExit(main())
