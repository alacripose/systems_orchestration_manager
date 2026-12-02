"""Locate the dialin / spectrogram voice renderer the owner named, now that the target is known.

The owner answered that it is in **popit-shell**, and that the dev kit would have answered the question.
The kit's own constants say why: `devkit.pin.SOURCE` is
`F:/Documents/popit-shell/tools/cua_devkit` and `devkit.prose.SHELL` is `F:/Documents`, so popit-shell
is the family shell this kit is taken from, not a sibling of equal distance.

This probe reads popit-shell through the same routed path every other office act uses — a kept probe
that does the reaching, with the result written back through `Dispatch`. It answers four questions the
design needs and cannot guess:

  1. **Is there a dialin renderer, and what is it called on disk?** The owner calls it "dialin"; the
     file may be `dial_in`, `dialin`, or a mode inside a spectrogram module.
  2. **Is it currently unused?** The owner says "currently unused", so it should have no importers —
     and that is checkable by searching for its own module name.
  3. **What is a spectrogram in this codebase?** Which representation the existing renderer already
     produces: STFT frames, mel bands, or image input. The radio renderer has to consume the same one.
  4. **Where is the Axis star machinery?** The owner wants dual-signed stars per
     instrument/melody/voice, and the family already has stars over `libritts_r` recordings.

    python probes/dialin_locate.py
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402
from devkit import pin  # noqa: E402  # the family shell, resolved by the kit rather than by hand

SCHEMA = "popit.dialin-locate/1"
SHELL = pathlib.Path(pin.SOURCE).parents[2]          # F:/Documents/popit-shell
PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()

TEXT = {".py", ".ts", ".mts", ".mjs", ".js", ".json", ".md", ".toml", ".yaml", ".yml", ".sh", ".rs"}
SKIP = re.compile(r"node_modules|\.git|__pycache__|\.venv|/dist/|\\dist\\")
PATTERNS = {
    "dialin": re.compile(r"dial[-_ ]?in", re.I),
    "spectrogram": re.compile(r"spectro(gram)?", re.I),
    "voice_render": re.compile(r"voice.{0,12}render|render.{0,12}voice", re.I),
    "axis_star": re.compile(r"axis[_ -]?star|star[_ -]?axis|\bstars?\b.{0,20}axis", re.I),
    "libritts": re.compile(r"libri[-_]?tts", re.I),
    "tracker": re.compile(r"\btracker\b|pattern.{0,10}row|\bticks?\b", re.I),
}


def scan(root: pathlib.Path) -> dict:
    """Every text file under the shell that mentions one of the names, with the line."""
    hits: dict[str, list[dict]] = {name: [] for name in PATTERNS}
    files = 0
    for path in root.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in TEXT:
            continue
        if SKIP.search(path.as_posix()):
            continue
        try:
            if path.stat().st_size > 1_500_000:
                continue
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        files += 1
        for name, pattern in PATTERNS.items():
            for match in pattern.finditer(text):
                if len(hits[name]) >= 30:
                    break
                line_no = text[:match.start()].count("\n") + 1
                line = ""
                lines = text.splitlines()
                if line_no <= len(lines):
                    line = lines[line_no - 1].strip()[:160]
                hits[name].append({"path": path.as_posix(),
                                   "relative": path.relative_to(root).as_posix(),
                                   "line": line_no, "text": line})
    return {"root": root.as_posix(), "text_files_scanned": files, "hits": hits}


def module_readers(root: pathlib.Path, module_stem: str) -> list[str]:
    """Who imports a module — the check for the owner's "currently unused" claim."""
    readers: list[str] = []
    if not module_stem:
        return readers
    pattern = re.compile(rf"(import|from)\s+\S*{re.escape(module_stem)}", re.I)
    for path in root.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in TEXT or SKIP.search(path.as_posix()):
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        if path.stem == module_stem:
            continue
        if pattern.search(text):
            readers.append(path.relative_to(root).as_posix())
    return sorted(readers)[:20]


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--receipt", action="store_true")
    args = parser.parse_args(argv[1:])

    if not SHELL.is_dir():
        print(json.dumps({"schema": SCHEMA, "refused": "shell-absent", "path": str(SHELL)}, indent=2))
        return 2

    result = scan(SHELL)

    # The renderer itself, if the name appears in a filename rather than only in prose.
    named_files = [path.relative_to(SHELL).as_posix() for path in SHELL.rglob("*")
                   if path.is_file() and re.search(r"dial[-_ ]?in|spectro", path.name, re.I)
                   and not SKIP.search(path.as_posix())]

    # "currently unused" is a claim about importers, so measure it.
    stems = sorted({pathlib.Path(name).stem for name in named_files})
    importers = {stem: module_readers(SHELL, stem) for stem in stems}

    report = {
        "schema": SCHEMA,
        "shell": SHELL.as_posix(),
        "how_the_shell_was_resolved": "devkit.pin.SOURCE -> parents[2]; not typed by hand",
        "text_files_scanned": result["text_files_scanned"],
        "named_files": named_files,
        "importers": importers,
        "hits": {name: rows for name, rows in result["hits"].items()},
        "summary": {
            "dialin_hits": len(result["hits"]["dialin"]),
            "spectrogram_hits": len(result["hits"]["spectrogram"]),
            "axis_star_hits": len(result["hits"]["axis_star"]),
            "libritts_hits": len(result["hits"]["libritts"]),
            "named_renderer_files": len(named_files),
            "unused": all(not readers for readers in importers.values()) if importers else None,
        },
    }
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"  shell: {SHELL}  ({result['text_files_scanned']} text files scanned)")
    print(f"  renderer-named files: {named_files or 'none'}")
    print(f"  importers: {importers or 'n/a'}")
    print()
    for name in PATTERNS:
        rows = result["hits"][name]
        print(f"  {name:14s} {len(rows):2d} hit(s)")
        for row in rows[:5]:
            print(f"      {row['relative']}:{row['line']}  {row['text'][:88]}")
    print(f"\n  digest: {report['digest']}")

    if args.receipt:
        ledger = Ledger(OWN)
        dispatch = Dispatch(OWN, ledger)
        dispatch.call("write_file", {"path": f"{BASE}/reports/dialin-locate.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="dialin-locate", named=len(named_files),
                      unused=report["summary"]["unused"], digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'dialin-locate.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
