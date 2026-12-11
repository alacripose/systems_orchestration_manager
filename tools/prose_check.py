"""Run the pinned family gate over the paths this commit stages.

The gate is the one source at `prose-fundamentals/tools/family_prose_gate.py`. The pin is the
newest commit in the repository, by git ls-remote, and it is the commit every CI file fetches. The sha256 below
is over this Windows checkout's CRLF bytes; the blob at the pin, which is what CI checks out, is
`626f0459a8a37a561faf71d86aab7f0493ef8d6b51d285422a27b0c285cec9ad`. A different file is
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
PIN = "3de8be73c521526792cc28bd4ebb726b8dbbe13e"
DIGEST = "9305cb71e64f326e9f2408c72051add028a699e8376060bdd98759ce85101921"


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
