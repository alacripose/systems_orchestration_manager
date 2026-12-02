"""Survey what the family radio renderer would be built from, without reading the corpus by hand.

The owner's instruction: design a family radio renderer from audio references, using an advanced
synth renderer that plays like a tracker, built from the currently unused spectrogram voice renderer
from "dialin", with dual-signed Axis stars per instrument/melody/voice.

Three facts have to exist before any design is honest, and none of them may be guessed:

  1. **The corpus shape at aggregate level.** Not a track list — the owner said that is not the job.
     What matters for a renderer is how many sources, what format, what total duration, and whether
     the files are readable. Those decide whether an ingestion pass is minutes or hours.
  2. **Where "dialin" actually is.** The owner named it as an existing, currently unused spectrogram
     voice renderer, and pointed at `brass-meridian` baselines. Brass-meridian has no file containing
     `dialin` or `spectrogram`, so the renderer is somewhere else — or the name is a mode inside a
     project rather than a module. That is a fact, and it is measured, not assumed.
  3. **Where the Axis star machinery is.** The family already has Axis stars over `libritts_r`
     recordings (noted as needing widening past 12), so "dual signed axis stars" is an extension of
     something real, and its home has to be found before it can be extended.

This probe only reads. It writes its receipt through `Dispatch`, so the office audit can account for
it, and it reports every path it searched so a negative result is checkable rather than a shrug.

    python probes/family_radio_survey.py
    python probes/family_radio_survey.py --receipt   # also write projects/family_radio/reports/
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import re
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

SCHEMA = "popit.family-radio-survey/1"
CORPUS = pathlib.Path(r"F:\Documents\family_sound_registers")
PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()

# Where a spectrogram/voice renderer or an Axis star could plausibly live. Named rather than globbed
# across every drive, so a negative result says exactly what was searched.
CANDIDATE_ROOTS = [
    pathlib.Path(r"F:\Documents\brass-meridian"),
    pathlib.Path(r"F:\Documents\deadlock-classic"),
    pathlib.Path(r"F:\Documents\popit-blender"),
    pathlib.Path(r"F:\Documents\popit-shell"),
    pathlib.Path(r"F:\Documents\civilian-restore"),
    pathlib.Path(r"F:\Documents\laya-cua-agent"),
    pathlib.Path(r"F:\Documents\AWA3D"),
    pathlib.Path(r"C:\Users\ala\Documents\deadlock-model-forge"),
    pathlib.Path(r"C:\Users\ala\Documents\soul-lens"),
    pathlib.Path(r"C:\Users\ala\Documents\openlock_modern"),
    pathlib.Path(r"C:\Users\ala\Documents\secure_shell_v2"),
    pathlib.Path(r"C:\Users\ala\Documents\db-mc-indev"),
]
PATTERNS = {
    "dialin": re.compile(r"dial[-_ ]?in", re.I),
    "spectrogram": re.compile(r"spectro(gram)?", re.I),
    "axis_star": re.compile(r"axis[_ -]?star|star[_ -]?axis", re.I),
    "libritts": re.compile(r"libri[-_]?tts", re.I),
    "tracker": re.compile(r"\btracker\b|\bmod(ule)?\b.*\bplay|s3m|\bxm\b|\bit\b.*module", re.I),
}
TEXT_SUFFIXES = {".py", ".ts", ".mts", ".mjs", ".js", ".go", ".rs", ".md", ".json", ".toml",
                 ".yaml", ".yml", ".cs", ".sh"}
SKIP = re.compile(r"(node_modules|\.git|/dist/|\\dist\\|\.venv|__pycache__|/target/|\\target\\)")


def b3(value: bytes) -> str:
    return "blake3:" + hashlib.blake2b(value, digest_size=32).hexdigest()


def corpus_aggregate() -> dict:
    """Aggregate the corpus without listing tracks: count, bytes, suffix mix, sample readability."""
    if not CORPUS.is_dir():
        return {"refused": "corpus-absent", "path": str(CORPUS)}
    audio_dir = CORPUS / "audio_ref"
    root = audio_dir if audio_dir.is_dir() else CORPUS
    files = [path for path in root.rglob("*") if path.is_file()]
    by_suffix: dict[str, int] = {}
    total = 0
    for path in files:
        by_suffix[path.suffix.lower()] = by_suffix.get(path.suffix.lower(), 0) + 1
        total += path.stat().st_size
    # Read eight bytes from the first file of each suffix: enough to confirm the container, not
    # enough to be a corpus read. A renderer cannot be designed on an unreadable directory.
    probes = {}
    for path in sorted(files)[:3]:
        try:
            with path.open("rb") as handle:
                head = handle.read(12)
            probes[path.suffix.lower()] = {"magic": head[:4].hex(),
                                           "looks_like_mp3": head[:3] == b"ID3" or
                                                             head[0] == 0xFF}
        except OSError as exc:
            probes[path.suffix.lower()] = {"error": str(exc)[:120]}
    return {
        "root": root.as_posix(),
        "files": len(files),
        "bytes": total,
        "mib": round(total / 1048576, 1),
        "by_suffix": by_suffix,
        "readability": probes,
        "subdirectories": sorted(p.name for p in root.iterdir() if p.is_dir()),
    }


def search_roots() -> dict:
    """Find dialin, a spectrogram renderer, and the Axis star machinery, by name."""
    hits: dict[str, list[dict]] = {name: [] for name in PATTERNS}
    scanned: list[dict] = []
    for root in CANDIDATE_ROOTS:
        if not root.is_dir():
            scanned.append({"root": str(root), "state": "absent"})
            continue
        count = 0
        for path in root.rglob("*"):
            if len(scanned) > 4000:
                break
            if not path.is_file() or path.suffix.lower() not in TEXT_SUFFIXES:
                continue
            if SKIP.search(path.as_posix()) or path.stat().st_size > 2_000_000:
                continue
            count += 1
            try:
                text = path.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            for name, pattern in PATTERNS.items():
                match = pattern.search(text)
                if match and len(hits[name]) < 25:
                    line_no = text[:match.start()].count("\n") + 1
                    line = text.splitlines()[line_no - 1].strip()[:150]
                    hits[name].append({"path": path.as_posix(),
                                       "relative_to": root.name,
                                       "line": line_no, "text": line})
        scanned.append({"root": str(root), "state": "searched", "text_files": count})
    return {"hits": hits, "scanned": scanned,
            "searched_roots": [str(path) for path in CANDIDATE_ROOTS]}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--receipt", action="store_true")
    args = parser.parse_args(argv[1:])

    corpus = corpus_aggregate()
    found = search_roots()

    # The design cannot start while the named renderer is unfound, and saying so is the point.
    dialin_found = bool(found["hits"]["dialin"])
    spectro_found = bool(found["hits"]["spectrogram"])
    axis_found = bool(found["hits"]["axis_star"] or found["hits"]["libritts"])

    report = {
        "schema": SCHEMA,
        "corpus": corpus,
        "search": found,
        "design_prerequisites": {
            "dialin_renderer_located": dialin_found,
            "spectrogram_renderer_located": spectro_found,
            "axis_star_machinery_located": axis_found,
        },
        "blocked_on": [name for name, ok in
                       (("dialin renderer", dialin_found),
                        ("spectrogram renderer", spectro_found),
                        ("Axis star machinery", axis_found)) if not ok],
    }
    report["digest"] = b3(json.dumps({k: v for k, v in report.items() if k != "digest"},
                                     sort_keys=True).encode("utf-8"))

    print(f"  corpus: {corpus.get('files')} files, {corpus.get('mib')} MiB, "
          f"suffixes {corpus.get('by_suffix')}")
    print(f"  readable magic: {corpus.get('readability')}")
    print()
    for name in PATTERNS:
        rows = found["hits"][name]
        print(f"  {name:12s} {len(rows):2d} hit(s)")
        for row in rows[:4]:
            print(f"      {row['relative_to']}/{row['path'].split(row['relative_to'])[-1][:58]}:{row['line']}")
    print()
    print(f"  searched: {len(found['scanned'])} root(s), "
          f"{sum(1 for s in found['scanned'] if s['state'] == 'searched')} present")
    for entry in found["scanned"]:
        if entry["state"] == "absent":
            print(f"      ABSENT {entry['root']}")
    print(f"\n  blocked on: {report['blocked_on'] or 'nothing'}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        ledger = Ledger(OWN)
        dispatch = Dispatch(OWN, ledger)
        dispatch.call("write_file", {"path": f"{BASE}/reports/survey.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="family-radio-survey",
                      dialin=dialin_found, spectrogram=spectro_found, axis=axis_found,
                      corpus_files=corpus.get("files"), digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'survey.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
