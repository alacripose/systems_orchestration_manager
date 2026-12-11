"""Run the pinned family gate over the paths this commit stages.

The gate is the one source at `prose-fundamentals/tools/family_prose_gate.py`. The pin is the
commit every CI file fetches; the sha256 below is the file at that commit. A different file is
`prose-pin-mismatch`, a refusal, not a pass.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
GATE = pathlib.Path("F:/Documents/prose-fundamentals/tools/family_prose_gate.py")
PIN = "aaa0d0e4fc70378b911df2b638054081850a9a4a"
DIGEST = "3d8a602a7fac63a588f484b1c87f37b428d1478dfba747d07c283ae73dcf5e88"


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--paths", nargs="*", default=[])
    args = parser.parse_args(argv)
    if not GATE.is_file():
        print("prose-checker-absent: the pinned gate is not on disk")
        return 2
    digest = hashlib.sha256(GATE.read_bytes()).hexdigest()
    if digest != DIGEST:
        print(f"prose-pin-mismatch: wanted {DIGEST}, got {digest}")
        return 2
    spec = importlib.util.spec_from_file_location("family_prose_gate", GATE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    paths = [pathlib.Path(item) for item in args.paths]
    hits, seen = module.scan(paths)
    report = {"pin": PIN, "gate": str(GATE), "sha256": digest,
              "prose_files": len(paths), "prose_strings": seen,
              "findings": len(hits), "state": "pass" if not hits else "refused",
              "sample": hits[:20]}
    print(json.dumps(report, indent=2))
    return 0 if not hits else 1


if __name__ == "__main__":
    raise SystemExit(main())
