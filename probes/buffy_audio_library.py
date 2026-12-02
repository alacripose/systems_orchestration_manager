"""Measure what Buffy built in the audio folder — read locally, receipted through the kit.

The owner's correction, verbatim: *"Why are you doing this it's not your job? Buffy has already been
working in that folder and created a better audio ref library."*

That is a scoping failure with a specific shape. The work item said *"open the
F:\\Documents\\family_sound_registers\\ so we can **design out** the family radio renderer from audio
references"* — design, not build the audio analysis. And earlier in this session the owner said
*"buffy also needs the family audio registers design docs and schema we discussed earlier"*, which
settles the division of labour:

  * **this office** — the design docs, the schemas, the gate, the renderer contract;
  * **Buffy** — the audio reference library and the ingestion that reads it.

I went on to build a synthetic descriptor and a weighted mixer inside `projects/family_radio/`, which
duplicates work she has already done in the folder the owner named. The honest response is to read what
she built and hand her the artefacts that were the actual ask, not to keep building beside her.

## Why this reads locally and not over the carrier

A first attempt sent `F:/Documents/family_sound_registers` to the Debian machine over an Axis ticket and
got **zero files** — because that path is on the **Windows** side, and `Dispatch._inside` correctly
refuses a path outside the office root. The sanctioned shape for reaching outside the root, named in
`AGENTS.md`, is a **kept probe under `probes/` whose own script does the reaching**, with every
*write* routed through `Dispatch`. That is what this file does: the probe reads the folder, the receipt
is a `write_file` call, so the office audit can account for every byte the kit produced.

    python probes/buffy_audio_library.py
"""
from __future__ import annotations

import argparse
import datetime
import json
import pathlib
import subprocess
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()
FOLDER = pathlib.Path("F:/Documents/family_sound_registers")
AUDIO_SUFFIXES = {".mp3", ".wav", ".flac", ".ogg", ".m4a", ".opus"}
TEXT_SUFFIXES = {".json", ".md", ".txt", ".yaml", ".yml", ".csv", ".toml"}
SKIP = {".git", "__pycache__", "node_modules", ".venv"}


def git(*args: str) -> str:
    proc = subprocess.run(["git", "-C", str(FOLDER), *args], capture_output=True, text=True,
                          encoding="utf-8", errors="replace", timeout=180)
    return (proc.stdout or proc.stderr or "").strip()


def walk() -> tuple[list[dict], list[dict], list[dict]]:
    """Every file, split into audio, documents and everything else, with sizes and dates."""
    audio: list[dict] = []
    docs: list[dict] = []
    other: list[dict] = []
    for path in sorted(FOLDER.rglob("*")):
        if not path.is_file():
            continue
        if SKIP & set(path.parts):
            continue
        stat = path.stat()
        row = {"path": path.relative_to(FOLDER).as_posix(), "bytes": stat.st_size,
               "mtime": datetime.datetime.fromtimestamp(stat.st_mtime).isoformat(timespec="seconds")}
        suffix = path.suffix.lower()
        if suffix in AUDIO_SUFFIXES:
            audio.append(row)
        elif suffix in TEXT_SUFFIXES:
            docs.append(row)
        else:
            other.append(row)
    return audio, docs, other


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--receipt", action="store_true")
    args = parser.parse_args(argv[1:])

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    if not FOLDER.is_dir():
        print(f"  {FOLDER} is not a directory on this side")
        return 1

    audio, docs, other = walk()
    directories = sorted({path.relative_to(FOLDER).as_posix()
                          for path in FOLDER.rglob("*")
                          if path.is_dir() and not (SKIP & set(path.parts))})

    report = {
        "schema": "popit.buffy-audio-library/1",
        "folder": FOLDER.as_posix(),
        "read_by": "this probe, locally; the office root does not contain the folder and the Debian "
                   "carrier cannot see a Windows path — the sanctioned shape for reaching outside is "
                   "a kept probe that does the reaching and receipts through Dispatch",
        "owner_correction": ("Buffy has already been working in that folder and created a better audio "
                             "ref library; the audio side is hers, the design docs are this office's"),
        "summary": {
            "audio_files": len(audio),
            "audio_bytes": sum(row["bytes"] for row in audio),
            "document_files": len(docs),
            "other_files": len(other),
            "directories": len(directories),
        },
        "directories": directories,
        "documents": docs,
        "audio_sample": audio[:20],
        "audio_extensions": sorted({pathlib.PurePosixPath(row["path"]).suffix.lower()
                                    for row in audio}),
        "git": {"log": git("log", "--oneline", "-15").splitlines(),
                "status": git("status", "--short").splitlines()[:30],
                "head": git("rev-parse", "--short", "HEAD")},
    }
    # The date range answers "has she been working here recently", which a count cannot.
    if audio or docs:
        stamps = sorted(row["mtime"] for row in (audio + docs))
        report["summary"]["oldest"] = stamps[0]
        report["summary"]["newest"] = stamps[-1]
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"  {FOLDER}")
    print(f"  audio: {report['summary']['audio_files']} file(s), "
          f"{report['summary']['audio_bytes'] / 1048576:.1f} MiB, "
          f"{report['audio_extensions']}")
    print(f"  documents: {report['summary']['document_files']}   other: "
          f"{report['summary']['other_files']}   directories: {report['summary']['directories']}")
    if report["summary"].get("newest"):
        print(f"  newest: {report['summary']['newest']}   oldest: {report['summary']['oldest']}")
    print(f"\n  directories:")
    for line in directories[:20]:
        print(f"    {line}")
    print(f"\n  documents ({len(docs)}):")
    for row in docs[:24]:
        print(f"    {row['path'][:100]}  {row['bytes']} B")
    print(f"\n  git head: {report['git']['head']}")
    for line in report["git"]["log"][:10]:
        print(f"    {line[:110]}")
    if report["git"]["status"]:
        print(f"  uncommitted ({len(report['git']['status'])}):")
        for line in report["git"]["status"][:12]:
            print(f"    {line[:110]}")
    print(f"\n  digest: {report['digest']}")

    if args.receipt:
        ledger = Ledger(OWN)
        dispatch = Dispatch(OWN, ledger)
        dispatch.call("write_file", {"path": f"{BASE}/reports/buffy-audio-library.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="buffy-audio-library",
                      audio=report["summary"]["audio_files"],
                      documents=report["summary"]["document_files"],
                      digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'buffy-audio-library.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
