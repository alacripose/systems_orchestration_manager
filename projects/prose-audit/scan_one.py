"""One root, one process: print the gate's project report as JSON."""
from __future__ import annotations

import importlib.util
import json
import pathlib
import sys

GATE = pathlib.Path("F:/Documents/prose-fundamentals/tools/family_prose_gate.py")
spec = importlib.util.spec_from_file_location("family_prose_gate", GATE)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
print(json.dumps(module.scan_project(sys.argv[1], 1)))
