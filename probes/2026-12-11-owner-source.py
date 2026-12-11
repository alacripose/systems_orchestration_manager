"""Build the honest source for the fixture block, and the restore table for 40 registers.

Two files, each written as one act through the pinned `devkit.dispatch.Dispatch` door:

  docs/audits/2026-12-11-block-owner-source.md   the owner text, quoted from e6f8b5b^, line by line
  evidence/2026-12-11-register-loss/restore-table.tsv   one row per missing block line

The text is never typed here. It is sliced out of `git show e6f8b5b^:AGENTS.md`, so a byte in the
note is a byte in that commit. Every line carries its own digest, and the note carries the digest of
the whole file and of the extracted block.

The table's `restore_at` is the old line number, because the rebuild restores the pre-injection
block shape. `part` names which quotation in the note the row comes from. A part F row is a line a
prose rewrite altered, so the owner text goes back over the altered line. A part E row is the
header digest, which the rebuild recomputes and never copies.
"""
from __future__ import annotations

import json
import pathlib
import subprocess
import sys

ROOT = pathlib.Path("F:/Documents/systems_orchestration_manager")
sys.path.insert(0, str(ROOT))

from devkit.dispatch import Dispatch  # noqa: E402

COMMIT = "e6f8b5be20f2121749a49a32cbef704ead4608fe"
NOTE = "docs/audits/2026-12-11-block-owner-source.md"
TABLE = "evidence/2026-12-11-register-loss/restore-table.tsv"
DATA = ROOT / "evidence" / "2026-12-11-register-loss"

PARTS = {
    "A": ("The Work surface paragraph", [4]),
    "B": ("The system-message example", [12, 13]),
    "C": ("The honeypot example", [29, 30, 31, 32, 33, 34, 35, 36, 37]),
    "D": ("The Debian-side row as the owner wrote it", [73]),
    "E": ("The header digest line, which the rebuild recomputes", [79]),
}


def digest(data: bytes) -> str:
    try:
        import blake3

        return "blake3:" + blake3.blake3(data).hexdigest()
    except Exception:  # noqa: BLE001
        import hashlib

        return "sha256:" + hashlib.sha256(data).hexdigest()


def show(rev: str) -> str:
    done = subprocess.run(
        ["git", "-C", str(ROOT), "show", rev + ":AGENTS.md"],
        capture_output=True, text=True, encoding="utf-8",
    )
    if done.returncode != 0:
        raise SystemExit("git-show-failed: " + rev)
    return done.stdout


def text_digest(value: str) -> str:
    return digest(value.encode("utf-8"))


def build_note() -> str:
    old = show(COMMIT + "^")
    lines = old.split("\n")
    body: list[str] = []
    body.append("# The owner text of the fixture block, before the injected lines")
    body.append("")
    body.append("This note is the honest source for the block rebuild. Every quotation below is sliced "
                "out of one file at one commit. Nothing here is retyped.")
    body.append("")
    body.append("| Item | Value |")
    body.append("|---|---|")
    body.append(f"| Commit | `{COMMIT}` |")
    body.append(f"| File at that commit | `AGENTS.md`, the parent of the commit |")
    body.append(f"| Command | `git show {COMMIT}^:AGENTS.md` |")
    body.append(f"| Lines in that file | {len(lines) - 1} |")
    body.append(f"| Digest of that file | `{digest(old.encode('utf-8'))}` |")
    body.append("")
    for name, (title, numbers) in PARTS.items():
        body.append(f"## Part {name}: {title}")
        body.append("")
        body.append("| Old line | Bytes | Digest |")
        body.append("|---:|---:|---|")
        for number in numbers:
            value = lines[number - 1]
            body.append(f"| {number} | {len(value.encode('utf-8'))} | `{text_digest(value)}` |")
        body.append("")
        body.append("```")
        for number in numbers:
            body.append(lines[number - 1])
        body.append("```")
        body.append("")
    body.append("## What the injected commit changed")
    body.append("")
    body.append("| Old line | State now |")
    body.append("|---|---|")
    body.append("| 4 | replaced by three lines, two of them upper case |")
    body.append("| 12, 13 | deleted |")
    body.append("| 29 to 37 | deleted |")
    body.append("| 73 | `<user>` rewritten to `alacrity` |")
    body.append("| 79 | digest value changed |")
    body.append("")
    body.append("## How a rebuild uses this note")
    body.append("")
    body.append("A rebuilt block carries part A at line 4, part B at lines 12 and 13, part C at lines 29 "
                "to 37, and part D at line 73. Part E is recomputed, because the digest is over the "
                "generator's own clause list and not over the block's text. A check compares each "
                "written line with the digest in this note.")
    body.append("")
    return "\n".join(body)


def build_table() -> tuple[str, dict]:
    rows = ["project\troot\told_line\trestore_at\tpart\ttext_digest\tnote_ref\tbytes"]
    counts: dict[str, int] = {}
    for summary in (DATA / "summary.tsv").read_text(encoding="utf-8").splitlines()[1:]:
        cells = summary.split("\t")
        if len(cells) < 9:
            continue
        project, root, _baseline, _old, _now, missing, _inblock, _after, _status = cells[:9]
        if not missing.isdigit() or int(missing) == 0:
            continue
        path = DATA / (project + ".missing.tsv")
        if not path.is_file():
            continue
        for line in path.read_text(encoding="utf-8").splitlines()[1:]:
            cells2 = line.split("\t")
            if len(cells2) < 3:
                continue
            number, value = int(cells2[0]), cells2[2]
            if number in (4,):
                part = "A"
            elif number in (12, 13):
                part = "B"
            elif 29 <= number <= 37:
                part = "C"
            elif number == 73:
                part = "D"
            elif number == 79:
                part = "E"
            elif number <= 80:
                part = "F"
            else:
                part = "X"
            if part == "X":
                continue
            ref = f"owner-L{number}" if part != "F" else f"altered-block-line-{number}"
            rows.append("\t".join([project, root, str(number), str(number), part,
                                   text_digest(value), ref, str(len(value.encode("utf-8")))]))
            counts[part] = counts.get(part, 0) + 1
    return "\n".join(rows) + "\n", counts


def main() -> int:
    door = Dispatch(ROOT)
    note = build_note()
    answer = door.call("write_file", {"path": NOTE, "content": note})
    note_path = ROOT / NOTE
    note_bytes = note_path.read_bytes()
    print(json.dumps({"note": NOTE, "bytes": answer.get("bytes"),
                      "lines": len(note.splitlines()),
                      "digest": digest(note_bytes), "commit": COMMIT}, sort_keys=True))

    table, counts = build_table()
    answer = door.call("write_file", {"path": TABLE, "content": table})
    table_path = ROOT / TABLE
    print(json.dumps({"table": TABLE, "bytes": answer.get("bytes"),
                      "rows": len(table.splitlines()) - 1,
                      "digest": digest(table_path.read_bytes()),
                      "by_part": counts}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
