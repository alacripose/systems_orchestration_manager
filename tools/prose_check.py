"""Run the pinned family gate over the paths this commit stages.

The gate is the one source at `prose-fundamentals/tools/family_prose_gate.py`. The pin is the
newest commit in the repository, by git ls-remote, and it is the commit every CI file fetches. The sha256 below
is over this Windows checkout's CRLF bytes; the blob at the pin, which is what CI checks out, is
`b9d4b7598b424e4a821f0f2b9767ddbdb4194bac6dc23389610696033504107f`. A different file is
`prose-pin-mismatch`, a refusal, not a pass.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
# The gate is found from this file, so the same bytes run on the desktop and on the
# Debian transport, where an F:/ literal is not a path.
GATE_CANDIDATES = (
    pathlib.Path(os.environ["PROSE_FUNDAMENTALS_GATE"]) if os.environ.get("PROSE_FUNDAMENTALS_GATE") else None,
    ROOT.parent / "prose-fundamentals" / "tools" / "family_prose_gate.py",
    pathlib.Path("F:/Documents/prose-fundamentals/tools/family_prose_gate.py"),
)
GATE = next((p for p in GATE_CANDIDATES if p is not None and p.is_file()), GATE_CANDIDATES[1])
PIN = "213cfe828927dbef7ed0a568749bf6587d92eb5b"
DIGEST = "14b815410e049841e78ef65d8b4c04b2fd5b2e922664a967e55b07b27f3ebfa7"


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--paths", nargs="*", default=[])
    # A path with a space must survive the shell. The hook writes one path per line to a
    # file and names it here, so no name is split or converted between index and gate.
    parser.add_argument("--paths-file", default=None)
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
    names = list(args.paths)
    if args.paths_file:
        text = pathlib.Path(args.paths_file).read_text(encoding="utf-8", errors="replace")
        names += [line for line in text.splitlines() if line.strip()]
    present, unreadable = [], []
    for name in names:
        candidate = pathlib.Path(name)
        if candidate.is_file() or candidate.is_symlink() or candidate.exists():
            present.append(candidate)
        else:
            # A staged name that is not on disk is reported, never handed to the gate: a path
            # the gate cannot open raised OSError 22 and stopped the commit with a traceback.
            unreadable.append(name)
    hits, seen = module.scan(present)
    report = {"pin": PIN, "gate": str(GATE), "sha256": digest,
              "prose_files": len(present), "prose_strings": seen, "unreadable": unreadable,
              "findings": len(hits), "state": "pass" if not hits else "refused",
              "sample": hits[:20]}
    print(json.dumps(report, indent=2))
    return 0 if not hits else 1


if __name__ == "__main__":
    raise SystemExit(main())
