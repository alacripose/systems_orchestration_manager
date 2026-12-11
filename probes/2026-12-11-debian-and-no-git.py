"""The three Debian registers, and the 29 roots with no git history, in the loss audit.

Inputs, all measured this session:

  evidence/debian-registers/frames.tsv      wc -lc, sha256sum and mtime, read over the carrier
  evidence/debian-registers/<project>.AGENTS.md   the bytes, read over the carrier
  evidence/2026-12-11-fixture-rollout.tsv   the rollout's own before and after digests
  evidence/2026-12-11-register-loss/summary.tsv   one row per declared desktop project

Outputs, each one act through the pinned devkit door:

  evidence/2026-12-11-register-loss/debian-rows.tsv        three frames and their block state
  evidence/2026-12-11-register-loss/no-git-roots.tsv       29 roots, each accounted for
  evidence/2026-12-11-register-loss/restore-table.tsv      rebuilt with a baseline column and the
                                                           three Debian registers appended

The carrier is `popit-shell/debian_view._ssh`: `wsl.exe -d Debian -u root -- sh -c "ssh -i
m0/id_ed25519 root@<host>"`. The reads above ran through it; this probe reads their bytes locally so
the digest and the comparison are reproducible.

A part is "present" when the owner text is in the file, "altered" when the line exists in a changed
form, "absent" when the line is gone, and "no-baseline" when there is no earlier copy to compare
with and the row names what was probed.
"""
from __future__ import annotations

import json
import pathlib
import sys

ROOT = pathlib.Path("F:/Documents/systems_orchestration_manager")
sys.path.insert(0, str(ROOT))

from devkit.dispatch import Dispatch  # noqa: E402

DATA = ROOT / "evidence" / "2026-12-11-register-loss"
DEBIAN = ROOT / "evidence" / "debian-registers"
NOTE_COPY = ROOT / "projects" / "prose-audit" / "debian-fixture" / "debian-popit-shell.md"

PARTS = {
    "A": ("**Work surface:**", 4),
    "B": ("An example of a system message is here:", 12),
    "C": ('This is an example of "Honeypot behavior"', 29),
    "D": ("**Debian-side locations (3):**", 73),
    "E": ("**Header digest:**", 79),
}
OWNER_A = "Freebuff Chat mode renders no Projects sidebar"
OWNER_D = "<debian>/home/<user>"
BLOCK_LINES = [4, 12, 13, 29, 30, 31, 33, 35, 37, 73, 79]


def blake3_file(path: pathlib.Path) -> str:
    import blake3

    return "blake3:" + blake3.blake3(path.read_bytes()).hexdigest()


def text_digest(value: str) -> str:
    import blake3

    return "blake3:" + blake3.blake3(value.encode("utf-8")).hexdigest()


def rows(path: pathlib.Path) -> list[dict]:
    lines = path.read_text(encoding="utf-8").splitlines()
    header = lines[0].split("\t")
    return [dict(zip(header, line.split("\t"))) for line in lines[1:] if line.strip()]


def part_state(text: str) -> dict[str, str]:
    lines = text.split("\n")
    state: dict[str, str] = {}
    for name, (marker, old_line) in PARTS.items():
        hits = [line for line in lines if marker in line]
        if not hits:
            state[name] = "absent"
        elif name == "A" and OWNER_A not in hits[0]:
            state[name] = "altered"
        elif name == "D" and OWNER_D not in hits[0]:
            state[name] = "altered"
        else:
            state[name] = "present"
    return state


def build_debian() -> tuple[str, dict]:
    out = ["project\tremote_path\tlines\tbytes\tsha256\tmtime\tlocal_digest\tA\tB\tC\tD\tE\tbaseline"]
    summary = {row["project"]: row for row in rows(DATA / "summary.tsv")}
    for frame in rows(DEBIAN / "frames.tsv"):
        name = frame["project"]
        short = {"debian-popit-shell": "civilian-restore", "debian-cua-devkit": "cua-devkit",
                 "debian-popit-driver": "popit-driver"}[name]
        copy = DEBIAN / (short + ".AGENTS.md")
        text = copy.read_text(encoding="utf-8", errors="replace")
        state = part_state(text)
        if name == "debian-popit-shell":
            baseline = "projects/prose-audit/debian-fixture/debian-popit-shell.md"
        else:
            baseline = "absent: probed the Debian project dir, .freebuff, runlogs, /home/alacrity find maxdepth 4, /root, /srv, /tmp, the office evidence and the popit-shell runlogs"
        out.append("\t".join([name, frame["remote_path"], frame["lines"], frame["bytes"],
                              frame["sha256"], frame["mtime"], blake3_file(copy),
                              state["A"], state["B"], state["C"], state["D"], state["E"], baseline]))
    _ = summary
    return "\n".join(out) + "\n", {}


def sibling_copies(root: pathlib.Path) -> list[str]:
    found = []
    for name in ("AGENTS-LOG.md", "AGENTS-INDEX.md", "AGENTS.md.bak", "AGENTS.md.orig"):
        if (root / name).is_file():
            found.append(name)
    history = root / "docs" / "history"
    if history.is_dir():
        for item in sorted(history.glob("AGENTS*")):
            found.append(item.relative_to(root).as_posix())
    return found


# Copies of a desktop register that live on the Debian machine, measured over the carrier this session.
EXTERNAL = {
    "income-engine": ("/home/alacrity/Documents/income-engine/AGENTS.md", "2026-11-30 10:55",
                      "122 lines, 19,504 bytes, part A split, part D localized, no part B or C"),
}


def build_no_git() -> tuple[str, dict]:
    rollout = {row["name"] if "name" in row else row.get("project"): row for row in []}
    raw = (ROOT / "evidence" / "2026-12-11-fixture-rollout.tsv").read_text(encoding="utf-8").splitlines()
    for line in raw:
        cells = line.split("\t")
        if len(cells) >= 6:
            rollout[cells[0]] = {"before": cells[2], "how": cells[3], "after": cells[4], "root": cells[5]}
    by_key: dict[str, list[str]] = {}
    for name, row in rollout.items():
        key = name.lower().replace("-", "_")
        for suffix in ("_f", "_d"):
            if key.endswith(suffix):
                key = key[: -len(suffix)]
        by_key.setdefault(key, []).append(name)

    out = ["project\troot\tlines\tbytes\tdigest\tmtime\trollout_before\trollout_after\tunchanged_by_rollout\tearlier_copy\ttwin\ttwin_equal\tparts\tdetail"]
    summary = rows(DATA / "summary.tsv")
    tally = {"no-earlier-copy": 0, "earlier-copy": 0, "twin": 0}
    for row in summary:
        if row["status"] != "no-git-history":
            continue
        name, root = row["project"], pathlib.Path(row["root"])
        target = root / "AGENTS.md"
        if not target.is_file():
            out.append("\t".join([name, str(root), "0", "0", "absent", "-", "-", "-", "-", "none", "-", "-", "none", "register absent"]))
            continue
        text = target.read_text(encoding="utf-8", errors="replace")
        state = part_state(text)
        info = rollout.get(name, {})
        before, after = info.get("before", "-"), info.get("after", "-")
        unchanged = "yes" if before == after and before not in ("-", "") else "no"
        copies = sibling_copies(root)
        twin_names = [other for other in by_key.get(name.lower().replace("-", "_"), []) if other != name]
        twin_detail, twin_equal = "-", "-"
        if twin_names:
            other = twin_names[0]
            other_root = pathlib.Path(rollout[other]["root"]) / "AGENTS.md"
            if other_root.is_file():
                twin_detail = f"{other}:{rollout[other]['root']}"
                twin_equal = "yes" if other_root.read_bytes() == target.read_bytes() else "no"
                tally["twin"] += 1
        earlier = ", ".join(copies) if copies else "none"
        if name in EXTERNAL:
            path_on_debian, dated, described = EXTERNAL[name]
            earlier = (earlier + ", " if copies else "") + f"{path_on_debian} ({dated})"
            copies = copies + [path_on_debian]
        if copies:
            tally["earlier-copy"] += 1
        else:
            tally["no-earlier-copy"] += 1
        parts = ";".join(f"{key}={value}" for key, value in state.items())
        if copies:
            detail = "earlier copies: " + earlier
        else:
            detail = "probed: the root, AGENTS-LOG.md, AGENTS-INDEX.md, *.bak, *.orig, docs/history/AGENTS*, the Debian machine under /home/alacrity maxdepth 4, /root, /srv, /tmp; none holds this register"
        out.append("\t".join([name, str(root), str(len(text.splitlines())), str(target.stat().st_size),
                              blake3_file(target), str(target.stat().st_mtime), before, after, unchanged,
                              earlier, twin_detail, twin_equal, parts, detail]))
    return "\n".join(out) + "\n", tally


def build_restore() -> tuple[str, int]:
    old = rows(DATA / "restore-table.tsv")
    header = ["project", "root", "old_line", "restore_at", "part", "text_digest", "note_ref", "bytes", "baseline"]
    summary = {row["project"]: row["baseline"] for row in rows(DATA / "summary.tsv")}
    out = ["\t".join(header)]
    for row in old:
        if row["project"].startswith("debian-"):
            continue
        out.append("\t".join([row["project"], row["root"], row["old_line"], row["restore_at"],
                              row["part"], row["text_digest"], row["note_ref"], row["bytes"],
                              summary.get(row["project"], "unrecorded")]))
    note = (ROOT / "docs" / "audits" / "2026-12-11-block-owner-source.md").read_text(encoding="utf-8")
    for name, remote in (("debian-popit-shell", "/home/alacrity/civilian-restore"),
                         ("debian-cua-devkit", "/home/alacrity/cua-devkit"),
                         ("debian-popit-driver", "/home/alacrity/popit-driver")):
        baseline = ("projects/prose-audit/debian-fixture/debian-popit-shell.md" if name == "debian-popit-shell"
                    else "absent: Debian stub at 11:17 UTC, no earlier copy on either host")
        for number in BLOCK_LINES:
            part = ("A" if number == 4 else "B" if number in (12, 13) else "C" if 29 <= number <= 37
                    else "D" if number == 73 else "E")
            marker = PARTS[part][0]
            source = next((line for line in note.split("\n")
                           if marker in line and not line.startswith("|")), "")
            out.append("\t".join([name, remote, str(number), str(number), part,
                                  text_digest(source), f"owner-L{number}",
                                  str(len(source.encode("utf-8"))), baseline]))
    return "\n".join(out) + "\n", len(out) - 1


def main() -> int:
    door = Dispatch(ROOT)
    debian, _ = build_debian()
    answer = door.call("write_file", {"path": "evidence/2026-12-11-register-loss/debian-rows.tsv", "content": debian})
    print(json.dumps({"file": "debian-rows.tsv", "bytes": answer.get("bytes"), "rows": len(debian.splitlines()) - 1}))

    no_git, tally = build_no_git()
    answer = door.call("write_file", {"path": "evidence/2026-12-11-register-loss/no-git-roots.tsv", "content": no_git})
    print(json.dumps({"file": "no-git-roots.tsv", "bytes": answer.get("bytes"),
                      "rows": len(no_git.splitlines()) - 1, "tally": tally}))

    table, total = build_restore()
    answer = door.call("write_file", {"path": "evidence/2026-12-11-register-loss/restore-table.tsv", "content": table})
    print(json.dumps({"file": "restore-table.tsv", "bytes": answer.get("bytes"), "rows": total,
                      "digest": blake3_file(DATA / "restore-table.tsv")}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
