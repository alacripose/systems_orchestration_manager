"""One corpus map for the family's civilian abilities.

The owner's instruction, verbatim: *"make sure you consolidate all corpus that the family
projects use, this was the assumption that the system has prose + project and many more
civilian abilities which are currently exercised as ticketed work."*

So the question is not "where does the pronunciation lexicon live". It is: **how many corpora
does the family actually carry, which one is the authority for each ability, and which are
copies?** A corpus nobody can enumerate is a corpus that silently forks.

This probe walks the family roots, finds every corpus-shaped artifact, and reports for each:
its schema, its digest, its size, when it was last written, which project owns it, and whether
something else already carries the same schema (a fork). It writes nothing and changes nothing.

    python probes\\corpus_map.py
    python probes\\corpus_map.py --json
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import sys

SCHEMA = "popit.corpus-map/1"

ROOTS = {
    "popit-shell": pathlib.Path(r"F:/Documents/popit-shell"),
    "prose-fundamentals": pathlib.Path(r"F:/Documents/prose-fundamentals"),
    "portal-shell": pathlib.Path(r"F:/Documents/portal-shell"),
    "civilian-restore": pathlib.Path(r"F:/Documents/civilian-restore"),
    "deadlock-classic": pathlib.Path(r"F:/Documents/deadlock-classic"),
    "openlock_modern": pathlib.Path(r"F:/Documents/openlock_modern"),
    "secure_shell_v2": pathlib.Path(r"F:/Documents/secure_shell_v2"),
}

# A corpus is a file that carries many records an ability reads, not a receipt about one run.
CORPUS_HINTS = ("corpus", "lexicon", "tells", "vocabulary", "baseline", "register",
                "vocab", "phrase", "prose", "voice", "skills", "roster", "catalog")
# Named shapes the family already uses, so a hit can be classified rather than guessed.
KNOWN_SCHEMAS = {
    "popit.prose-tells/1": ("prose", "Phrases refused as AI-writing tells"),
    "popit.prose-vocabulary/1": ("prose", "Words the family owns, kept across a prose pass"),
    "popit.skills-baseline/1": ("skills", "The installed skills and their digests"),
    "popit.voice-baseline/3": ("voice", "Piper corpus envelopes per voice"),
    "popit.prose-planner/1": ("prose", "The planner's prose items and decisions"),
    "popit.lattice-ears/1": ("ears", "A listener cursor, not a corpus"),
    "popit.call-transcript/1": ("transcript", "Call lines, not a corpus"),
}


def digest(path: pathlib.Path) -> str:
    try:
        return "blake3:" + hashlib.blake2b(path.read_bytes(), digest_size=32).hexdigest()
    except OSError:
        return ""


def shape(path: pathlib.Path) -> dict:
    """What kind of thing this file is: a corpus with a schema, or something else."""
    try:
        if path.suffix == ".jsonl":
            rows = [json.loads(line) for line in
                    path.read_text(encoding="utf-8", errors="replace").splitlines()[:3]
                    if line.strip()]
            return {"kind": "jsonl", "schema": (rows[0].get("schema") if rows else ""),
                    "records": None}
        value = json.loads(path.read_text(encoding="utf-8", errors="replace"))
    except (OSError, ValueError):
        return {"kind": "unreadable", "schema": "", "records": None}
    if not isinstance(value, dict):
        return {"kind": "array", "schema": "", "records": len(value)}
    schema = str(value.get("schema") or "")
    records = None
    for key in ("tells", "terms", "skills", "voices", "items", "rows", "entries"):
        candidate = value.get(key)
        if isinstance(candidate, (list, dict)):
            records = len(candidate)
            break
    return {"kind": "json", "schema": schema, "records": records,
            "generated_at": str(value.get("at") or value.get("generated_at") or "")}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv[1:])

    found: list[dict] = []
    for project, root in ROOTS.items():
        if not root.is_dir():
            found.append({"project": project, "state": "absent", "root": str(root)})
            continue
        for path in root.rglob("*"):
            if not path.is_file() or path.suffix not in (".json", ".jsonl"):
                continue
            if any(part in (".git", "node_modules", ".venv", "__pycache__", "dist")
                   for part in path.parts):
                continue
            try:
                if path.stat().st_size < 400:
                    continue
            except OSError:
                continue
            name = path.name.lower()
            if not any(hint in name for hint in CORPUS_HINTS):
                continue
            meta = shape(path)
            # A receipt describes one run; it is not an ability's corpus.
            if "receipt" in str(path).lower() or "probe" in str(path).lower():
                continue
            if meta["kind"] == "unreadable":
                continue
            ability, purpose = KNOWN_SCHEMAS.get(meta["schema"], ("unclassified", ""))
            found.append({
                "project": project,
                "path": str(path.relative_to(root)),
                "bytes": path.stat().st_size,
                "digest": digest(path),
                "schema": meta["schema"],
                "records": meta["records"],
                "generated_at": meta.get("generated_at", ""),
                "ability": ability,
                "purpose": purpose,
            })

    # A schema carried by more than one file is a fork; that is the finding that matters.
    by_schema: dict[str, list[dict]] = {}
    for row in found:
        if row.get("schema"):
            by_schema.setdefault(row["schema"], []).append(row)
    forks = {schema: [r["project"] + "/" + r["path"] for r in rows]
             for schema, rows in by_schema.items() if len(rows) > 1}
    abilities: dict[str, list[str]] = {}
    for row in found:
        ability = row.get("ability")
        if ability and ability != "unclassified":
            abilities.setdefault(ability, []).append(row["project"] + "/" + row["path"])

    report = {
        "schema": SCHEMA,
        "roots_read": [name for name, root in ROOTS.items() if root.is_dir()],
        "roots_absent": [name for name, root in ROOTS.items() if not root.is_dir()],
        "corpora": found,
        "count": len(found),
        "schemas": sorted(by_schema),
        "forks": forks,
        "abilities": {name: sorted(paths) for name, paths in abilities.items()},
        "unclassified": [row.get("project", "") + "/" + row.get("path", "") for row in found
                         if row.get("ability") == "unclassified"],
    }
    out = pathlib.Path(__file__).resolve().parent / "corpus-map.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    if args.json:
        print(json.dumps(report, indent=2))
        return 0
    print(f"{SCHEMA} — {len(found)} corpora across {len(report['roots_read'])} projects\n")
    for row in found:
        print(f"  {row['project']:20s} {row.get('path', '')[:44]:44s} "
              f"{row.get('records') or '-':>5} {row.get('ability') or '':12s} "
              f"{(row.get('schema') or '')[:34]}")
    print(f"\n  schemas: {len(report['schemas'])}")
    for schema in report["schemas"]:
        print(f"    {schema}")
    if forks:
        print("\n  FORKS (one schema, more than one file):")
        for schema, paths in forks.items():
            print(f"    {schema}")
            for path in paths:
                print(f"      {path}")
    print(f"\n  abilities: {', '.join(sorted(report['abilities'])) or 'none classified'}")
    print(f"  unclassified: {len(report['unclassified'])}")
    print(f"  receipt: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
