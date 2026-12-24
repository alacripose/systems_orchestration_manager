"""Run the pinned family gate over staged paths and ratchet against the baseline.

The gate is the one source at `prose-fundamentals/tools/family_prose_gate.py`. The pin is the
newest commit in the repository, by git ls-remote, and it is the commit every CI file fetches. The sha256 below
is over this Windows checkout CRLF bytes; the blob at the pin, which is what CI checks out, is
`626f0459a8a37a561faf71d86aab7f0493ef8d6b51d285422a27b0c285cec9ad`. A different file is
`prose-pin-mismatch`, a refusal, not a pass.
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import importlib.util
import json
import os
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
GATE_CANDIDATES = [
    pathlib.Path(os.environ["PROSE_FUNDAMENTALS_GATE"]) if os.environ.get("PROSE_FUNDAMENTALS_GATE") else None,
    ROOT.parent / "prose-fundamentals" / "tools" / "family_prose_gate.py",
]
if len(ROOT.parents) > 3:
    GATE_CANDIDATES.append(ROOT.parents[3] / "prose-fundamentals" / "tools" / "family_prose_gate.py")
GATE_CANDIDATES.extend([
    pathlib.Path("/mnt/f/Documents/prose-fundamentals/tools/family_prose_gate.py"),
    pathlib.Path("F:/Documents/prose-fundamentals/tools/family_prose_gate.py"),
])
GATE = next((p for p in GATE_CANDIDATES if p is not None and p.is_file()), GATE_CANDIDATES[1])
PIN = "3de8be73c521526792cc28bd4ebb726b8dbbe13e"
DIGEST = "9305cb71e64f326e9f2408c72051add028a699e8376060bdd98759ce85101921"


class FakePath:
    def __init__(self, text, rel):
        self.text = text
        pp = pathlib.PurePosixPath(rel)
        self.suffix = pp.suffix or ".md"
        self.name = pp.name
        self.stem = pp.stem
        self.parts = pp.parts

    def read_text(self, encoding=None, errors=None):
        return self.text


def norm(code):
    if code.startswith("sentence-budget"):
        return "sentence-budget"
    if code.startswith("paragraph-budget"):
        return "paragraph-budget"
    if code.startswith("word:"):
        return "word-choice"
    return code


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--paths", nargs="*", default=[])
    parser.add_argument("--paths-file", default=None)
    parser.add_argument("--baseline", default="probes/T-EMBER-0011/baseline.json")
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
    split_spec = importlib.util.spec_from_file_location("split_lib_guard", ROOT / "probes" / "T-EMBER-0011" / "split_lib.py")
    split_lib = importlib.util.module_from_spec(split_spec)
    split_spec.loader.exec_module(split_lib)
    names = list(args.paths)
    if args.paths_file:
        text = pathlib.Path(args.paths_file).read_text(encoding="utf-8", errors="replace")
        names += [line for line in text.splitlines() if line.strip()]
    bpath = pathlib.Path(args.baseline)
    if not bpath.is_file():
        print(json.dumps({"state": "refused", "refusal": "baseline-absent", "baseline": str(bpath)}, indent=2))
        return 2
    try:
        base = json.loads(bpath.read_text(encoding="utf-8"))
        base_files = base["files"]
        if not isinstance(base_files, dict):
            raise ValueError("files")
    except Exception as exc:
        print(json.dumps({"state": "refused", "refusal": "baseline-unreadable", "baseline": str(bpath), "detail": str(exc)}, indent=2))
        return 2
    present, unreadable = [], []
    for name in names:
        candidate = pathlib.Path(name)
        if candidate.is_file() or candidate.is_symlink() or candidate.exists():
            rel = candidate.as_posix()
            if candidate.is_absolute():
                try:
                    rel = candidate.relative_to(pathlib.Path.cwd()).as_posix()
                except ValueError:
                    pass
            present.append((rel, candidate))
        else:
            unreadable.append(name)
    higher, new_entries, paragraph_guard = [], [], []
    prose_strings = 0
    findings = 0
    for rel, candidate in present:
        try:
            raw = candidate.read_text(encoding="utf-8", errors="replace")
        except OSError:
            unreadable.append(rel)
            continue
        after = module.rewrite(raw)["after"]
        seen, counted, read = module.scan_file(FakePath(after, rel))
        prose_strings += read
        cur = collections.Counter(norm(code) for number, code, detail in seen)
        findings += sum(cur.values())
        old = base_files.get(rel)
        if old is None:
            for rule, number in sorted(cur.items()):
                if number > 0:
                    new_entries.append({"file": rel, "rule": rule, "old": 0, "new": number})
        else:
            allowed, reason = split_lib.split_guard({k: int(v) for k, v in old.items()}, {k: int(v) for k, v in cur.items()})
            if not allowed:
                paragraph_guard.append({"file": rel, "rule": "paragraph-guard", "old": int(old.get("paragraph-budget", 0)), "new": int(cur.get("paragraph-budget", 0)), "reason": reason})
            for rule, number in sorted(cur.items()):
                if rule in ("sentence-budget", "paragraph-budget"):
                    continue
                if rule not in old:
                    new_entries.append({"file": rel, "rule": rule, "old": 0, "new": number})
                elif number > int(old.get(rule, 0)):
                    higher.append({"file": rel, "rule": rule, "old": int(old.get(rule, 0)), "new": number})
    refused = bool(higher or new_entries or paragraph_guard or unreadable)
    for item in higher:
        print("prose-baseline-refused: file=%s rule=%s old=%d new=%d" % (item["file"], item["rule"], item["old"], item["new"]))
    for item in new_entries:
        print("prose-baseline-refused: file=%s rule=%s old=%d new=%d" % (item["file"], item["rule"], item["old"], item["new"]))
    for item in paragraph_guard:
        print("prose-baseline-refused: file=%s rule=paragraph-guard old=%d new=%d reason=%s" % (item["file"], item["old"], item["new"], item["reason"]))
    report = {
        "pin": PIN,
        "gate": str(GATE),
        "sha256": digest,
        "baseline": str(bpath),
        "prose_files": len(present),
        "prose_strings": prose_strings,
        "unreadable": unreadable,
        "findings": findings,
        "higher": higher[:50],
        "new_entries": new_entries[:50],
        "paragraph_guard": paragraph_guard[:50],
        "state": "refused" if refused else "pass",
    }
    print(json.dumps(report, indent=2))
    return 1 if refused else 0


if __name__ == "__main__":
    raise SystemExit(main())