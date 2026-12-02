"""Find the named renderer by filename first, then read only the files that could be it.

The first version of this probe read the contents of every text file under popit-shell and had to be
killed twice for running past ten minutes. That was the wrong order: a renderer called "dialin" or a
"spectrogram" module is named in its own filename, so the cheap pass answers the question and the
expensive pass only runs on candidates.

    pass 1  filenames + directory names matching dialin|spectro   (a directory walk, no reads)
    pass 2  contents of only those candidates, for the API shape
    pass 3  importers of each candidate module, by searching for its stem in the project's own source
            directories only — never node_modules, never the toolchain

Every step is bounded and reports what it skipped, so a negative is checkable.

    python probes/dialin_find.py
    python probes/dialin_find.py --receipt
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys
import time

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402
from devkit import pin  # noqa: E402

SCHEMA = "popit.dialin-find/1"
SHELL = pathlib.Path(pin.SOURCE).parents[2]
PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()

SKIP_DIRS = {"node_modules", ".git", "__pycache__", ".venv", "dist", "build", "target",
             ".mypy_cache", ".pytest_cache", ".ruff_cache", "site-packages"}
NAME = re.compile(r"dial[-_ ]?in|spectro", re.I)
SOURCE_SUFFIX = {".py", ".ts", ".mts", ".mjs", ".js", ".rs", ".go"}
TEXT_SUFFIX = SOURCE_SUFFIX | {".json", ".md", ".toml", ".yaml", ".yml", ".sh"}


def walk(root: pathlib.Path, deadline: float) -> tuple[list[pathlib.Path], dict]:
    """Walk without descending into dependency or build directories."""
    found: list[pathlib.Path] = []
    stats = {"visited": 0, "skipped_dirs": 0, "timed_out": False}
    stack = [root]
    while stack:
        if time.monotonic() > deadline:
            stats["timed_out"] = True
            break
        directory = stack.pop()
        stats["visited"] += 1
        try:
            for entry in directory.iterdir():
                if entry.is_symlink():
                    continue
                if entry.is_dir():
                    if entry.name.lower() in SKIP_DIRS:
                        stats["skipped_dirs"] += 1
                        continue
                    stack.append(entry)
                else:
                    found.append(entry)
        except OSError:
            continue
    return found, stats


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--receipt", action="store_true")
    parser.add_argument("--budget", type=int, default=240, help="walk budget in seconds")
    args = parser.parse_args(argv[1:])

    if not SHELL.is_dir():
        print(json.dumps({"schema": SCHEMA, "refused": "shell-absent", "path": str(SHELL)}, indent=2))
        return 2

    started = time.monotonic()
    files, walk_stats = walk(SHELL, started + args.budget)
    named = [path for path in files if NAME.search(path.name)]
    named_dirs = [path for path in (SHELL.rglob("*") if False else [])]  # names only, see below

    # Directory names matching the pattern, without a second walk: derive from the file paths.
    dir_hits = sorted({parent.relative_to(SHELL).as_posix()
                       for path in named for parent in path.parents
                       if parent != SHELL and NAME.search(parent.name)})

    candidates = []
    for path in named[:40]:
        entry = {"path": path.relative_to(SHELL).as_posix(),
                 "suffix": path.suffix.lower(), "bytes": path.stat().st_size}
        if path.suffix.lower() in TEXT_SUFFIX:
            try:
                text = path.read_text(encoding="utf-8", errors="replace")
                entry["lines"] = text.count("\n") + 1
                # A docstring says what the module claims to be, which is the cheapest way to tell
                # a renderer from a test fixture named after one.
                head = text.lstrip().splitlines()[:6]
                entry["head"] = [line[:110] for line in head]
                entry["defines"] = sorted(set(re.findall(r"^(?:def|class|function|export)\s+(\w+)",
                                                        text, re.M)))[:12]
            except OSError as exc:
                entry["error"] = str(exc)[:100]
        candidates.append(entry)

    # Importers: search the shell's own source directories only.
    stems = [path.stem for path in named if path.suffix.lower() in SOURCE_SUFFIX]
    importers: dict[str, list[str]] = {}
    source_files = [path for path in files if path.suffix.lower() in SOURCE_SUFFIX]
    for stem in sorted(set(stems))[:20]:
        pattern = re.compile(rf"\b{re.escape(stem)}\b")
        readers = []
        for path in source_files:
            if path.stem == stem:
                continue
            try:
                if path.stat().st_size > 800_000:
                    continue
                text = path.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            if pattern.search(text) and re.search(rf"(import|from|require)", text):
                readers.append(path.relative_to(SHELL).as_posix())
                if len(readers) >= 12:
                    break
        importers[stem] = readers

    report = {
        "schema": SCHEMA,
        "shell": SHELL.as_posix(),
        "how_the_shell_was_resolved": "devkit.pin.SOURCE -> parents[2]",
        "walk": {**walk_stats, "files_seen": len(files),
                 "seconds": round(time.monotonic() - started, 1)},
        "skipped_directories": sorted(SKIP_DIRS),
        "named_files": candidates,
        "named_directories": dir_hits,
        "importers": importers,
        "summary": {
            "named_files": len(named),
            "renderer_unused": (all(not readers for readers in importers.values())
                                if importers else None),
        },
    }
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"  shell: {SHELL}")
    print(f"  walk: {walk_stats['visited']} dirs, {len(files)} files, "
          f"{report['walk']['seconds']}s"
          + ("  TIMED OUT" if walk_stats["timed_out"] else ""))
    print(f"  named directories: {dir_hits or 'none'}")
    print(f"  named files: {len(candidates)}")
    for entry in candidates[:14]:
        print(f"    {entry['path'][:78]}  ({entry.get('lines', '?')} lines)")
        for line in entry.get("head", [])[:2]:
            print(f"        {line}")
    print(f"\n  importers: {importers}")
    print(f"  renderer unused: {report['summary']['renderer_unused']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        ledger = Ledger(OWN)
        dispatch = Dispatch(OWN, ledger)
        dispatch.call("write_file", {"path": f"{BASE}/reports/dialin-find.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="dialin-find", named=len(candidates),
                      unused=report["summary"]["renderer_unused"], digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'dialin-find.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
