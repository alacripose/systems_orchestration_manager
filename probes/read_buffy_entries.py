"""Read Buffy's `library.json` entry schema exactly, so the design document quotes her fields.

`reports/buffy-library-artefacts.json` established the top-level shape:

    library.json      { entries, next, version }        12,380 B
    candidates.json   { candidates, groups, generatedAt, referenceCount, scannedCount,
                        skippedFormat, skippedGame, version }        14,236 B
    approved.json     { paths }      2,260 B
    audio_ref/        65 files, 736.5 MiB   (a first pass in this session counted 32 / 324.2 MiB
                                             before Buffy worked here)

The `entries` array is the one that matters for the renderer contract: it is Buffy's *descriptor* — the
per-track record her ingestion writes. The design schema this office wrote
(`schemas/descriptor.schema.json`) was derived from a survey of a flat folder of 32 mp3s, so if her
entries carry a different set of fields then that schema is now **wrong** and has to be corrected
against hers rather than kept.

This probe prints:

  * every field name in `entries[0]`, with its type and one sample value;
  * the union of field names across all entries, so a field present on only some rows is visible;
  * the `next` shape, which is what the pipeline advances;
  * the same for `candidates[0]`, since that is where the analysis starts.

Nothing is written except the receipt.

    python probes/read_buffy_entries.py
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


def field_table(rows: list[dict], limit: int = 40) -> list[dict]:
    """Every field, its types across all rows, and one sample. Absent-on-some is visible."""
    names: list[str] = []
    for row in rows:
        for key in row:
            if key not in names:
                names.append(key)
    table = []
    for name in names[:limit]:
        values = [row.get(name) for row in rows if name in row]
        types = sorted({type(value).__name__ for value in values})
        sample = next((value for value in values if value not in (None, "", [], {})), None)
        table.append({"field": name, "types": types, "present_in": len(values),
                      "of_rows": len(rows),
                      "sample": sample if not isinstance(sample, (dict, list))
                                else json.dumps(sample)[:200]})
    return table


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--receipt", action="store_true")
    args = parser.parse_args(argv[1:])

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    library = json.loads((FOLDER / "tmp" / "library.json").read_text(encoding="utf-8"))
    candidates = json.loads((FOLDER / "tmp" / "candidates.json").read_text(encoding="utf-8"))

    entries = library.get("entries") or []
    entry_rows = [row for row in entries if isinstance(row, dict)]
    cand_rows = [row for row in (candidates.get("candidates") or []) if isinstance(row, dict)]

    report = {
        "schema": "popit.read-buffy-entries/1",
        "library": {
            "version": library.get("version"),
            "entries": len(entries),
            "next": library.get("next"),
            "entry_fields": field_table(entry_rows),
        },
        "candidates": {
            "version": candidates.get("version"),
            "generated_at": candidates.get("generatedAt"),
            "scanned": candidates.get("scannedCount"),
            "references": candidates.get("referenceCount"),
            "skipped_format": candidates.get("skippedFormat"),
            "skipped_game": candidates.get("skippedGame"),
            "count": len(cand_rows),
            "fields": field_table(cand_rows),
            "groups": (candidates.get("groups") or [])[:5],
        },
        "design_impact": {
            "claim": ("this office's schemas/descriptor.schema.json was derived from a flat survey of "
                      "32 mp3s; Buffy's entry shape is the real contract the renderer must consume"),
            "action": ("correct the descriptor schema against her entry fields, and target her "
                       "library rather than a folder"),
        },
    }
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    lib = report["library"]
    print(f"  library.json  version={lib['version']!r}  entries={lib['entries']}")
    print(f"  next: {json.dumps(lib['next'])[:300]}")
    print(f"\n  entry fields ({len(lib['entry_fields'])}):")
    for row in lib["entry_fields"]:
        print(f"    {row['field']:24s} {','.join(row['types']):14s} "
              f"{row['present_in']}/{row['of_rows']}  {json.dumps(row['sample'])[:90]}")

    cand = report["candidates"]
    print(f"\n  candidates.json  version={cand['version']!r}  count={cand['count']}  "
          f"scanned={cand['scanned']}  references={cand['references']}")
    print(f"  skipped: format={cand['skipped_format']} game={cand['skipped_game']}")
    print(f"\n  candidate fields ({len(cand['fields'])}):")
    for row in cand["fields"]:
        print(f"    {row['field']:24s} {','.join(row['types']):14s} "
              f"{row['present_in']}/{row['of_rows']}  {json.dumps(row['sample'])[:90]}")
    print(f"\n  digest: {report['digest']}")

    if args.receipt:
        ledger = Ledger(OWN)
        dispatch = Dispatch(OWN, ledger)
        dispatch.call("write_file", {"path": f"{BASE}/reports/buffy-entry-fields.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="read-buffy-entries", entries=lib["entries"],
                      digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'buffy-entry-fields.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
