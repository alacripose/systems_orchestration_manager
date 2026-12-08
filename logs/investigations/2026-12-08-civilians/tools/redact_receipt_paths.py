"""Redact Windows home paths from a JSON receipt without reformatting it.

The popit-shell pre-commit gate (`tools/secrets_gate.py:62`) refuses `[A-Za-z]:\\+Users\\+<name>`
anywhere in the tracked tree. `artifacts/receipts/prose-family.json` records eleven project paths as
`D:\\Users\\alacrity\\Documents\\...`, so the gate fails on the repository's own evidence artifact and no
commit in that repository can pass -- including commits that touch nothing in `artifacts/`.

This rewrites only the home component, leaving the project name and every other byte alone, then asserts
the file still parses as JSON. It does not touch the producer; see the ticket for that.

Usage: py -3 redact_receipt_paths.py <file.json> [--check]
"""

from __future__ import annotations

import json
import re
import sys

# Raw text in the file is JSON-escaped: `D:\\Users\\alacrity`. Match one or more backslashes.
HOME = re.compile(r"[A-Za-z]:\\+Users\\+[A-Za-z0-9 ._-]{2,}")


def maybe_head(path: str) -> str | None:
    """The single `X:\\Users\\<name>` value HEAD carries for this file, or None if not one value."""
    import subprocess

    try:
        blob = subprocess.run(["git", "show", f"HEAD:{path}"], capture_output=True, text=True,
                              check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        return None
    found = {match for match in HOME.findall(blob)}
    return found.pop() if len(found) == 1 else None


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(__doc__.strip().splitlines()[-1], file=sys.stderr)
        return 2
    path = argv[1]
    check_only = "--check" in argv[2:]
    restore = "--restore-user" in argv[2:]
    with open(path, "r", encoding="utf-8", newline="") as handle:
        original = handle.read()

    if restore:
        # The producer wrote a raw legacy home. Rewrite it to the family's own redaction token, as
        # portal-shell/AGENTS.md already does (`<legacy-home>/Documents/citadel_compiler`), rather than
        # guessing the raw bytes back. Only `<home>` introduced by this script is on disk.
        restored = original.replace("<home>", "<legacy-home>")
        json.loads(restored)
        with open(path, "w", encoding="utf-8", newline="") as handle:
            handle.write(restored)
        print(f"{path}: {original.count('<home>')} path(s) now <legacy-home>; JSON still parses")
        return 0

    hits = HOME.findall(original)
    if check_only:
        print(f"{path}: {len(hits)} home path(s)")
        return 1 if hits else 0

    redacted, count = HOME.subn("<home>", original)
    json.loads(redacted)  # refuse to write a file that no longer parses
    with open(path, "w", encoding="utf-8", newline="") as handle:
        handle.write(redacted)
    print(f"{path}: redacted {count} home path(s); JSON still parses")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
