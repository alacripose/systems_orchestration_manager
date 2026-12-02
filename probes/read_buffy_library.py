"""Read Buffy's library artefacts: what she built, so the design targets hers instead of a guess.

Measured in the folder the owner named — `F:/Documents/family_sound_registers`:

    audio_ref/            the audio (a first pass counted 32 mp3, 324.2 MiB, before Buffy worked here)
    tmp/library.json      12,380 B   <- the library
    tmp/candidates.json   14,236 B   <- what she considered
    tmp/approved.json      2,260 B   <- what she accepted
    harness/mcp.json         170 B   <- the harness she works through
    AGENTS.md             36,489 B   <- her instructions

The three `tmp/*.json` files are the answer to "what did she build". This probe reads them and reports
their **own** schema, so the design document can describe her library rather than a shape I invent.

The audio folder is read only to count and size it: the owner said not to care about the specific mp3
files, and this office's job is the renderer contract, not the corpus.

    python probes/read_buffy_library.py
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()
FOLDER = pathlib.Path("F:/Documents/family_sound_registers")
TARGETS = ("tmp/library.json", "tmp/candidates.json", "tmp/approved.json", "harness/mcp.json")


def shape(value, depth: int = 0) -> dict:
    """The structure of a JSON value, without its bulk. Keys and types, not every row."""
    if depth > 3:
        return {"type": type(value).__name__, "elided": "depth"}
    if isinstance(value, dict):
        return {"type": "object", "keys": sorted(value.keys())[:24],
                "shape": {key: shape(value[key], depth + 1) for key in sorted(value)[:12]}}
    if isinstance(value, list):
        return {"type": "array", "length": len(value),
                "item": shape(value[0], depth + 1) if value else None}
    text = str(value)
    return {"type": type(value).__name__, "value": text[:120]}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--receipt", action="store_true")
    args = parser.parse_args(argv[1:])

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    findings: dict[str, dict] = {}
    for relative in TARGETS:
        path = FOLDER / relative
        row: dict = {"present": path.is_file()}
        if path.is_file():
            text = path.read_text(encoding="utf-8", errors="replace")
            row["bytes"] = len(text.encode("utf-8"))
            try:
                payload = json.loads(text)
                row["parses"] = True
                row["shape"] = shape(payload)
                # The top-level keys are the schema she chose, quoted rather than summarised.
                row["top_level_keys"] = sorted(payload) if isinstance(payload, dict) else None
                if isinstance(payload, dict):
                    for key, value in payload.items():
                        if isinstance(value, list) and value:
                            row[f"first_{key}"] = value[0]
            except ValueError as error:
                row["parses"] = False
                row["error"] = str(error)[:200]
                row["head"] = text[:600]
        findings[relative] = row

    # The audio folder, counted only.
    audio_ref = FOLDER / "audio_ref"
    audio: list[dict] = []
    if audio_ref.is_dir():
        for path in sorted(audio_ref.rglob("*")):
            if path.is_file():
                audio.append({"name": path.name, "bytes": path.stat().st_size})

    report = {
        "schema": "popit.read-buffy-library/1",
        "folder": FOLDER.as_posix(),
        "why": ("the owner said Buffy already built a better audio reference library here, and that "
                "the audio side is not this office's job; this reads her artefacts so the design "
                "targets hers"),
        "artefacts": findings,
        "audio": {"count": len(audio), "bytes": sum(row["bytes"] for row in audio),
                  "sample": [row["name"] for row in audio[:10]]},
    }
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    for relative, row in findings.items():
        print(f"\n  === {relative}  {'PRESENT' if row['present'] else 'ABSENT'}")
        if not row["present"]:
            continue
        print(f"    {row['bytes']} B  parses={row.get('parses')}")
        if row.get("top_level_keys"):
            print(f"    top-level keys: {row['top_level_keys']}")
        for key in row.get("top_level_keys") or []:
            first = row.get(f"first_{key}")
            if first is not None:
                print(f"    {key}[0]: {json.dumps(first)[:220]}")
        if not row.get("parses"):
            print(f"    head: {row.get('head', '')[:220]}")
    print(f"\n  audio_ref: {report['audio']['count']} file(s), "
          f"{report['audio']['bytes'] / 1048576:.1f} MiB")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        ledger = Ledger(OWN)
        dispatch = Dispatch(OWN, ledger)
        dispatch.call("write_file", {"path": f"{BASE}/reports/buffy-library-artefacts.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="read-buffy-library",
                      artefacts=len(findings), digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'buffy-library-artefacts.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
