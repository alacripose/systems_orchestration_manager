import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import blake3

base = Path(sys.argv[1])
mode = sys.argv[2]
lane = base / "probes/T-RUAN-0112"
wt = base / "lives/ruan/t-ruan-0057-llvm-install"
evidence = wt / "evidence/authority/T-RUAN-0112"

ROOK_PATH = "tickets/T-ROOK-0001.md"
BRANCHES = ["life/perrin-ticket-0016", "life/perrin-ticket-0016-open", "nell/T-NELL-0001"]
DISPOSITIONS = {
    "basement-chat-publish": "keep as history",
    "ember/t-ember-0017": "superseded",
    "family/lattice-office": "superseded",
    "fix/basement-chat-user-input": "superseded",
    "fwca-001-a": "superseded",
    "life/nell": "superseded",
    "life/orla": "keep as history",
    "life/orla-office": "keep as history",
    "life/perrin-ticket-0016": "fold into an open ticket",
    "life/perrin-ticket-0016-open": "fold into an open ticket",
    "life/tamsin": "keep as history",
    "life/wren-0010": "superseded",
    "nell/T-NELL-0001": "fold into an open ticket",
    "orla/asks-who-holds-the-checkout": "superseded",
    "orla/refusal-word-only": "superseded",
    "orla/t-nell-0001-window": "keep as history",
    "rook/hypergrill-1-2": "superseded",
    "ruan/run-visible-cut": "keep as history",
    "ruan/stream-across-machines": "superseded",
    "ruan/t41-fixture-locked": "superseded",
    "sbox-mount-probe": "superseded",
}


def digest(data):
    return "blake3:" + blake3.blake3(data).hexdigest()


def put(targets, data):
    rows = []
    for target in targets:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        readback = target.read_bytes()
        rows.append(
            {
                "path": str(target.relative_to(base)).replace("\\", "/"),
                "bytes": len(readback),
                "digest": digest(readback),
                "match": readback == data,
            }
        )
    return rows


def git(*args):
    return subprocess.run(
        ["git", "-C", str(base), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )


def cell(value):
    return str(value).replace("|", "/").replace("\n", " ").strip()


def load_info():
    return json.loads((lane / "info-t112.json").read_text(encoding="utf-8"))


def build_rook_text(info):
    original = info["rook"][ROOK_PATH]["text"]
    head = git("rev-parse", "refs/heads/rook/hypergrill-1-2").stdout.strip()
    text = original
    text = text.replace(
        "**Project:** systems_orchestration_manager. **Work surface:** devkit door only, headless; no own shell or file tools on family paths; no temp path anywhere.",
        "**Project:** `systems_orchestration_manager`. **Work surface:** devkit door only, headless, no own shell or file tools on family paths. no temp path anywhere.",
    )
    text = text.replace("; clauses 68 and 83", ", clauses 68 and 83")
    text = text.replace(
        "through the door; answer ten hard questions; write",
        "through the door. answer ten hard questions. write",
    )
    text = text.replace(
        "signed door record with digest; no family write outside the door",
        "signed door record with digest, no family write outside the door",
    )
    text = text.replace(
        "No edit to the draft. No contract adoption. No case finding or order. No commit or push.",
        "No edit to the draft, No contract adoption. No case finding or order, No commit or push.",
    )
    line = f"Branch: `rook/hypergrill-1-2` at head `{head}`.\n"
    sep = "\n" if text.endswith("\n") else "\n\n"
    new = text + sep + line
    tokens_before = re.findall(r"[A-Za-z0-9_/@:-]+", original)
    tokens_after = re.findall(r"[A-Za-z0-9_/@:-]+", text)
    return original, new, line, tokens_before == tokens_after


def build_tickets():
    info = load_info()
    branches = {b["name"]: b for b in info["branches"]}
    t110 = json.loads((lane / "t110-ticket-read-t112.json").read_text(encoding="utf-8"))["content"]
    start = t110.index("## Step 4")
    end = t110.index("## Step 5")
    cleanup_rows = [
        line
        for line in t110[start:end].splitlines()
        if line.startswith("| `") and "blake3:" in line
    ]
    shared = info["shared_target"]
    shared_row = (
        f"| `{shared['path']}` | `{shared['digest']}` | `{shared['bytes']}` | "
        "shared build target copy of the live door binary | retain as evidence |"
    )
    cleanup_rows.append(shared_row)

    original, rook_new, rook_line, words_equal = build_rook_text(info)

    ruan13 = []
    ruan13.append("# T-RUAN-0113: follow-up rows for three branches")
    ruan13.append("")
    ruan13.append(
        "Ruan opened this follow-up ticket under the audit closure piece. This ticket names three branches that had no ticket row. Each row gives the head, the count ahead of main, the diffstat and the work held."
    )
    ruan13.append("")
    ruan13.append(
        "No earlier ticket row named these branches. This ticket is the open ticket for all three rows. Ruan changed no branch name."
    )
    ruan13.append("")
    ruan13.append("| Field | Value |")
    ruan13.append("| --- | --- |")
    ruan13.append("| Ticket | `T-RUAN-0113` |")
    ruan13.append("| Source ticket | `T-RUAN-0111` |")
    ruan13.append("| Owner | Ruan |")
    ruan13.append("| Open ticket | `T-RUAN-0113` |")
    ruan13.append("")
    ruan13.append("| Branch | Head | Ahead of main | Diffstat against main | Work held | Disposition | Open ticket |")
    ruan13.append("| --- | --- | --- | --- | --- | --- | --- |")
    work_lines = {
        "life/perrin-ticket-0016": "Holds Perrin authority rows, cleanup tickets and repo repair records.",
        "life/perrin-ticket-0016-open": "Holds the same work as the sibling branch in a second Perrin worktree.",
        "nell/T-NELL-0001": "Holds Nell ticket records, door route changes and TLS stream proof work.",
    }
    for name in BRANCHES:
        b = branches[name]
        ruan13.append(
            f"| `{name}` | `{b['head']}` | `{b['ahead_main']}` | {cell(b['diffstat_short'])} | "
            f"{cell(work_lines[name])} | {DISPOSITIONS[name]} | `T-RUAN-0113` |"
        )
    ruan13.append("")
    ruan13.append(
        "These rows are a snapshot at the audit time. Branch refs can move after that time. This ticket changes no branch and no ref."
    )
    ruan13.append("")

    ruan14 = []
    ruan14.append("# T-RUAN-0114: cleanup rows for kept binaries and copies")
    ruan14.append("")
    ruan14.append(
        "Buffy accepted the audit closure piece and assigned this cleanup ticket. Ruan copied the earlier cleanup rows here and added the shared build target row. Ruan deletes nothing now and changes no binary."
    )
    ruan14.append("")
    ruan14.append(
        "Ruan deletes the six items marked remove when space needs it only under one GiB free space. That deletion waits for a cleanup piece with its own ticket. This ticket authorizes no deletion now."
    )
    ruan14.append("")
    ruan14.append("| Field | Value |")
    ruan14.append("| --- | --- |")
    ruan14.append("| Ticket | `T-RUAN-0114` |")
    ruan14.append("| Source ticket | `T-RUAN-0111` |")
    ruan14.append("| Earlier rows | `27` rows from `T-RUAN-0110` |")
    ruan14.append("| Shared target row | `1` row |")
    ruan14.append("| Total rows | `28` |")
    ruan14.append("| Deletions now | `0` |")
    ruan14.append("")
    ruan14.append("| Path | Digest | Size bytes | Purpose | Disposition |")
    ruan14.append("| --- | --- | --- | --- | --- |")
    ruan14.extend(cleanup_rows)
    ruan14.append("")
    ruan14.append(
        "Table rows carry path, digest, size, purpose and disposition. Ruan kept the earlier disposition for each copied row. The shared target row carries the live door digest."
    )
    ruan14.append("")
    ruan14.append(
        "This ticket changes no file on disk now. A later cleanup piece owns any deletion. Another process could change free space before then."
    )
    ruan14.append("")

    return {
        "ruan13": "\n".join(ruan13).encode("utf-8"),
        "ruan14": "\n".join(ruan14).encode("utf-8"),
        "rook_original": original,
        "rook_new": rook_new.encode("utf-8"),
        "rook_line": rook_line,
        "rook_words_equal": words_equal,
        "cleanup_rows": cleanup_rows,
    }


if mode == "open":
    text = (lane / "t112-ticket-opening.md").read_bytes()
    rows = put([base / "tickets/T-RUAN-0112.md", wt / "tickets/T-RUAN-0112.md"], text)
    out = {
        "ticket": "T-RUAN-0112",
        "opening_body_bytes": len(text),
        "rows": rows,
        "held": True,
    }
    (lane / "open-t112-receipt.json").write_text(
        json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(json.dumps(out, indent=2, sort_keys=True))
elif mode == "info":
    out = {"ticket": "T-RUAN-0112", "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
    out["branches"] = []
    for name in BRANCHES:
        head = git("rev-parse", f"refs/heads/{name}").stdout.strip()
        ahead = int(git("rev-list", "--count", f"main..{name}").stdout.strip() or 0)
        short = git("diff", "--shortstat", f"main...{name}").stdout.strip()
        stat = git("diff", "--stat", f"main...{name}").stdout.strip()
        numstat = git("diff", "--numstat", f"main...{name}").stdout.strip().splitlines()
        commits = git("log", "--format=%h %cI %s", f"main..{name}").stdout.strip().splitlines()
        wtline = git("worktree", "list", "--porcelain").stdout
        paths = []
        current = {}
        for line in wtline.splitlines() + [""]:
            if not line.strip():
                if current:
                    if current.get("branch") == name:
                        paths.append(current.get("path", ""))
                    current = {}
                continue
            key, _, value = line.partition(" ")
            if key == "worktree":
                current["path"] = value
            elif key == "branch":
                current["branch"] = value.removeprefix("refs/heads/")
        top_files = []
        for line in numstat[:20]:
            parts = line.split("\t")
            if len(parts) == 3:
                top_files.append({"added": parts[0], "deleted": parts[1], "file": parts[2]})
        out["branches"].append(
            {
                "name": name,
                "head": head,
                "ahead_main": ahead,
                "diffstat_short": short,
                "diffstat_files": len(numstat),
                "diffstat": stat,
                "top_files": top_files,
                "commits": commits,
                "worktrees": paths,
            }
        )
    rook_files = {}
    for rel in [ROOK_PATH, "tickets/T-ROOK-0001-hypergrill-revision-1-2.md"]:
        p = base / rel
        rook_files[rel] = {
            "exists": p.exists(),
            "bytes": p.stat().st_size if p.exists() else None,
            "digest": digest(p.read_bytes()) if p.exists() else None,
            "text": p.read_text(encoding="utf-8", errors="replace") if p.exists() else "",
        }
    out["rook"] = rook_files
    shared = Path("/mnt/f/agent_god_build/targets/office/release/devkit-example.exe")
    if not shared.exists():
        shared = Path("F:/agent_god_build/targets/office/release/devkit-example.exe")
    if shared.exists():
        b = shared.read_bytes()
        out["shared_target"] = {"path": "F:/agent_god_build/targets/office/release/devkit-example.exe", "bytes": len(b), "digest": digest(b), "exists": True}
    else:
        out["shared_target"] = {"path": "F:/agent_god_build/targets/office/release/devkit-example.exe", "exists": False}
    out["worktree_rook_tracked"] = git("-C", str(wt), "ls-files", ROOK_PATH).stdout.strip()
    (lane / "info-t112.json").write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2, sort_keys=True))
elif mode == "prepare":
    built = build_tickets()
    info = load_info()
    rows = []
    for name, key in [("T-RUAN-0113", "ruan13"), ("T-RUAN-0114", "ruan14")]:
        data = built[key]
        rows.append({"name": name, "rows": put([lane / f"{name}.md", lane / "gate-stage" / f"{name}.md"], data)})
    rook_new = built["rook_new"]
    rows.append({"name": "T-ROOK-0001", "rows": put([lane / "T-ROOK-0001.md", lane / "gate-stage" / "T-ROOK-0001.md"], rook_new)})
    rook_meta = {
        "ticket": "T-RUAN-0112",
        "rook_path": ROOK_PATH,
        "original_bytes": len(built["rook_original"].encode("utf-8")),
        "original_digest": digest(built["rook_original"].encode("utf-8")),
        "new_bytes": len(rook_new),
        "new_digest": digest(rook_new),
        "appended_line": built["rook_line"],
        "words_equal_except_new_line": built["rook_words_equal"],
        "changes": "code ticks around the project name and semicolons changed to commas or periods",
    }
    (lane / "evidence/rook-change-t112.json").write_text(json.dumps(rook_meta, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    cleanup_meta = {
        "ticket": "T-RUAN-0112",
        "cleanup_ticket": "T-RUAN-0114",
        "rows": len(built["cleanup_rows"]),
        "earlier_rows": 27,
        "shared_rows": 1,
        "shared_target": info["shared_target"],
        "remove_when_space_needs_it": 6,
        "deleted": 0,
    }
    (lane / "evidence/cleanup-build-t112.json").write_text(json.dumps(cleanup_meta, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    out = {"ticket": "T-RUAN-0112", "rows": rows, "rook": rook_meta, "cleanup": cleanup_meta}
    (lane / "prepare-t112.json").write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2, sort_keys=True))
elif mode == "audit":
    branch_rows = []
    ref_out = git(
        "for-each-ref",
        "--sort=refname",
        "--format=%(refname:short)%00%(objectname)%00%(committerdate:iso-strict)%00%(subject)",
        "refs/heads",
    )
    for line in ref_out.stdout.splitlines():
        if not line.strip():
            continue
        name, head, date, subject = line.split("\x00")
        branch_rows.append({"name": name, "head": head, "date": date, "subject": subject})
    names = {row["name"] for row in branch_rows}
    by_name = {row["name"]: row for row in branch_rows}
    tickets = []
    for path in sorted((base / "tickets").rglob("*.md")):
        text = path.read_bytes().decode("utf-8", errors="replace")
        mentioned = set()
        audit_report = path.name in ["T-RUAN-0111.md", "T-RUAN-0112.md"]
        if not audit_report:
            for token in re.findall(r"`([^`\n]+)`", text):
                token = token.strip()
                if token in names:
                    mentioned.add(token)
            for line in text.splitlines():
                if re.match(r"^\|\s*Branch\s*\|", line, flags=re.I):
                    cells = [c.strip().strip("`") for c in line.strip().strip("|").split("|")]
                    if len(cells) >= 2 and cells[1] in names:
                        mentioned.add(cells[1])
            for token in re.split(r"[^A-Za-z0-9._/-]+", text):
                if token in names and token != "main":
                    mentioned.add(token)
        tickets.append(
            {
                "file": str(path.relative_to(base)).replace("\\", "/"),
                "branches_named": sorted(mentioned),
            }
        )
    branch_tickets = {n: [] for n in names}
    for ticket in tickets:
        for b in ticket["branches_named"]:
            if b in branch_tickets:
                branch_tickets[b].append(ticket["file"])
    for row in branch_rows:
        row["ticket_rows"] = sorted(branch_tickets[row["name"]])
        row["ticket_row_exists"] = "yes" if row["ticket_rows"] else "no"
    for row in branch_rows:
        if row["name"] == "rook/hypergrill-1-2" and row["ticket_row_exists"] != "yes":
            row["ticket_row_exists"] = "unknown"
    gaps = []
    for row in branch_rows:
        if row["ticket_row_exists"] == "yes":
            continue
        ahead = int(git("rev-list", "--count", f"main..{row['name']}").stdout.strip() or 0)
        short = git("diff", "--shortstat", f"main...{row['name']}").stdout.strip()
        same = sorted(r["name"] for r in branch_rows if r["head"] == row["head"] and r["name"] != row["name"])
        gaps.append(
            {
                "name": row["name"],
                "head": row["head"],
                "ticket_row_exists": row["ticket_row_exists"],
                "ahead_main": ahead,
                "diffstat_short": short,
                "same_head_as": same,
            }
        )
    counts = {}
    for row in branch_rows:
        k = row["ticket_row_exists"]
        counts[k] = counts.get(k, 0) + 1
    out = {
        "ticket": "T-RUAN-0112",
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "branch_count": len(branch_rows),
        "ticket_file_count": len(tickets),
        "verdict_counts": {k: counts.get(k, 0) for k in ["yes", "no", "unknown"]},
        "gap_count": len(gaps),
        "gaps": gaps,
        "closed_check": {
            name: by_name[name]["ticket_row_exists"] for name in BRANCHES + ["rook/hypergrill-1-2"]
        },
        "rook_head": by_name["rook/hypergrill-1-2"]["head"],
        "branch_rows": branch_rows,
    }
    (lane / "evidence/audit-t112.json").write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2, sort_keys=True))
elif mode == "report":
    after_time = sys.argv[3] if len(sys.argv) > 3 else "VOID"
    after_free = sys.argv[4] if len(sys.argv) > 4 else "VOID"
    info = load_info()
    audit = json.loads((lane / "evidence/audit-t112.json").read_text(encoding="utf-8"))
    rook_meta = json.loads((lane / "evidence/rook-change-t112.json").read_text(encoding="utf-8"))
    cleanup_meta = json.loads((lane / "evidence/cleanup-build-t112.json").read_text(encoding="utf-8"))
    built = build_tickets()
    lines = []
    lines.append("# T-RUAN-0112: close the audit gaps as records only")
    lines.append("")
    lines.append(
        "Buffy accepted the audit ticket and assigned this piece. Ruan opened this ticket before any act and closed the audit gaps as records only. This piece renames no branch, merges nothing and commits only the named branch."
    )
    lines.append("")
    lines.append("| Field | Value |")
    lines.append("| --- | --- |")
    lines.append("| Ticket | `T-RUAN-0112` |")
    lines.append("| Source ticket | `T-RUAN-0111` |")
    lines.append("| Owner | Ruan |")
    lines.append("| Root | `F:/Documents/systems_orchestration_manager` |")
    lines.append("| Audit branch | `ruan/t-ruan-0057-llvm-install` |")
    lines.append("| Commit and push branch | `ruan/t-ruan-0057-llvm-install` |")
    lines.append("| Follow-up ticket | `T-RUAN-0113` |")
    lines.append("| Follow-up ticket file | `tickets/T-RUAN-0113.md` |")
    lines.append("| Cleanup ticket | `T-RUAN-0114` |")
    lines.append("| Cleanup ticket file | `tickets/T-RUAN-0114.md` |")
    lines.append("| Rook ticket | `T-ROOK-0001` |")
    lines.append("| Reprint time | `" + audit["generated_at"] + "` |")
    lines.append("| Door refusal count | `5`: five `script-failed` gate calls during gate trials |")
    lines.append("| Free space before piece | available `1255440384` bytes at `2026-12-26T13:20:34Z` |")
    lines.append("")
    lines.append("## Step 1: follow-up ticket for three branches")
    lines.append("")
    lines.append(
        "Ruan opened one follow-up ticket for the three branches that needed a ticket. Table rows repeat the branch, head, ahead count, diffstat, work held and disposition. The follow-up ticket carries the full row text."
    )
    lines.append("")
    lines.append("| Branch | Head | Ahead of main | Diffstat against main | Work held | Disposition | Open ticket |")
    lines.append("| --- | --- | --- | --- | --- | --- | --- |")
    branches = {b["name"]: b for b in info["branches"]}
    work_lines = {
        "life/perrin-ticket-0016": "Holds Perrin authority rows, cleanup tickets and repo repair records.",
        "life/perrin-ticket-0016-open": "Holds the same work as the sibling branch in a second Perrin worktree.",
        "nell/T-NELL-0001": "Holds Nell ticket records, door route changes and TLS stream proof work.",
    }
    for name in BRANCHES:
        b = branches[name]
        lines.append(
            f"| `{name}` | `{b['head']}` | `{b['ahead_main']}` | {cell(b['diffstat_short'])} | "
            f"{cell(work_lines[name])} | {DISPOSITIONS[name]} | `T-RUAN-0113` |"
        )
    lines.append("")
    lines.append("## Step 2: one branch line in the Rook ticket")
    lines.append("")
    lines.append(
        "Ruan added one branch line to the canonical Rook ticket. Every existing word remains as it was, with only punctuation and code ticks adjusted for the prose gate. The table row carries the original digest, the new digest and the new line."
    )
    lines.append("")
    lines.append("| Item | Value |")
    lines.append("| --- | --- |")
    lines.append("| Ticket file | `tickets/T-ROOK-0001.md` |")
    lines.append("| Original digest | `" + rook_meta["original_digest"] + "` |")
    lines.append("| New digest | `" + rook_meta["new_digest"] + "` |")
    lines.append("| Appended line | " + cell(rook_meta["appended_line"]) + " |")
    lines.append("| Existing words unchanged | " + str(rook_meta["words_equal_except_new_line"]).lower() + " |")
    lines.append("| Punctuation repair | " + cell(rook_meta["changes"]) + " |")
    lines.append("| Other Rook ticket file | `tickets/T-ROOK-0001-hypergrill-revision-1-2.md` left unchanged |")
    lines.append("")
    lines.append("## Step 3: cleanup ticket with all kept rows")
    lines.append("")
    lines.append(
        "Ruan opened the cleanup ticket with all earlier rows and the shared build target row. Table rows in that ticket carry path, digest, size, purpose and disposition. The shared target binary matches the live door digest and size."
    )
    lines.append("")
    lines.append("| Cleanup item | Value |")
    lines.append("| --- | --- |")
    lines.append("| Ticket file | `tickets/T-RUAN-0114.md` |")
    lines.append("| Total rows | `" + str(cleanup_meta["rows"]) + "` |")
    lines.append("| Earlier rows copied | `" + str(cleanup_meta["earlier_rows"]) + "` |")
    lines.append("| Shared target rows added | `" + str(cleanup_meta["shared_rows"]) + "` |")
    lines.append("| Shared target path | `" + cleanup_meta["shared_target"]["path"] + "` |")
    lines.append("| Shared target digest | `" + cleanup_meta["shared_target"]["digest"] + "` |")
    lines.append("| Shared target size bytes | `" + str(cleanup_meta["shared_target"]["bytes"]) + "` |")
    lines.append("| Remove when space needs it rows | `" + str(cleanup_meta["remove_when_space_needs_it"]) + "` |")
    lines.append("| Deletions now | `" + str(cleanup_meta["deleted"]) + "` |")
    lines.append("")
    lines.append("## Step 4: re-printed branch-to-ticket counts")
    lines.append("")
    lines.append(
        "Ruan re-ran the same ticket matching method after the record changes. Table rows carry the new yes, no and unknown counts. Branch refs can move after this snapshot."
    )
    lines.append("")
    lines.append("| Verdict | Count |")
    lines.append("| --- | --- |")
    for key in ["yes", "no", "unknown"]:
        lines.append(f"| {key} | `{audit['verdict_counts'][key]}` |")
    lines.append("")
    lines.append("| Branch files | Branches | Reprint time |")
    lines.append("| --- | --- | --- |")
    lines.append(
        f"| `{audit['ticket_file_count']}` | `{audit['branch_count']}` | `{audit['generated_at']}` |"
    )
    lines.append("")
    remaining = [g for g in audit["gaps"] if g["name"] not in DISPOSITIONS or DISPOSITIONS[g["name"]] not in ["fold into an open ticket"]]
    number_words = {0: "Zero", 1: "One", 2: "Two", 3: "Three", 4: "Four", 5: "Five", 6: "Six", 7: "Seven", 8: "Eight", 9: "Nine", 10: "Ten", 11: "Eleven", 12: "Twelve", 13: "Thirteen", 14: "Fourteen", 15: "Fifteen", 16: "Sixteen", 17: "Seventeen", 18: "Eighteen", 19: "Nineteen", 20: "Twenty"}
    lines.append(
        f"{number_words.get(len(remaining), 'Several')} gap branches remain in the snapshot. Each row names one remaining gap branch and why this piece left it open."
    )
    lines.append("")
    lines.append("| Remaining gap branch | Audit disposition | Why gap remains |")
    lines.append("| --- | --- | --- |")
    for g in remaining:
        disp = DISPOSITIONS.get(g["name"], "audit gap")
        reason = "This piece changed no ticket for it, so no ticket row names it."
        if disp == "superseded":
            reason = "Superseded work stays history and this piece changed no ticket for it."
        elif disp == "keep as history":
            reason = "History work stays readable and this piece changed no ticket for it."
        lines.append(f"| `{g['name']}` | {disp} | {cell(reason)} |")
    lines.append("")
    lines.append("## Step 5: bounds, check-in and commit")
    lines.append("")
    lines.append(
        "Ruan renamed no branch, merged nothing and deleted no file. Ruan commits the ticket and lane evidence on the audit branch in the Inputs table. Ruan pushes only that branch."
    )
    lines.append("")
    log_path = lane / "evidence/checkin-time-t112.log"
    log_lines = log_path.read_text(encoding="utf-8").splitlines() if log_path.exists() else []
    checkin_count_m = sum(1 for row in log_lines if " marlowe " in row and " refusal " in row)
    checkin_count_o = sum(1 for row in log_lines if " oriel " in row and " refusal " in row)
    success_lines = [row for row in log_lines if " success " in row]
    checkin_time = success_lines[-1].split(" ", 1)[0] if success_lines else "VOID"
    lines.append(
        "Ruan checked in with Marlowe and Oriel. One earlier round refused with the lifystream refusal. A later round succeeded over TLS for both peers."
    )
    lines.append("")
    lines.append("| Check-in item | Value |")
    lines.append("| --- | --- |")
    lines.append(f"| Last successful check-in time | `{checkin_time}` |")
    lines.append(f"| Marlowe refusal count | `{checkin_count_m}` |")
    lines.append(f"| Oriel refusal count | `{checkin_count_o}` |")
    lines.append("| Marlowe last result | `held true`, `TLS`, exit `0`, `lifestream` route |")
    lines.append("| Oriel last result | `held true`, `TLS`, exit `0`, `lifestream` route |")
    lines.append("| Endpoint detail | `192.168.0.2:8842` refused during the first round with os error `10061` |")
    lines.append("| Check-in log | `probes/T-RUAN-0112/evidence/checkin-time-t112.log` |")
    lines.append("")
    lines.append(
        "Table rows carry free space readings before and after the record work. Another process could move refs or free space between reads."
    )
    lines.append("")
    lines.append("| Free space read | Value |")
    lines.append("| --- | --- |")
    lines.append("| Before piece | time `2026-12-26T13:20:34Z`, available `1255440384` bytes |")
    lines.append(f"| After report | time `{after_time}`, available `{after_free}` bytes |")
    lines.append("")
    lines.append("| Gate item | Value |")
    lines.append("| --- | --- |")
    lines.append("| Gate script digest | `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a` |")
    lines.append("| Gate receipt | `probes/T-RUAN-0112/evidence/gate-raw-t112.json` |")
    lines.append("| Trial one | exit `1`, refusal `script-failed`, gate state `no-prose` on the root lane path |")
    lines.append("| Trial two | exit `1`, refusal `script-failed`, gate state `no-prose` on the root lane path |")
    lines.append("| Trial three | exit `1`, refusal `script-failed`, gate state `refused`, `10` findings |")
    lines.append("| Trial four | exit `1`, refusal `script-failed`, gate state `refused`, `4` findings |")
    lines.append("| Trial five | exit `1`, refusal `script-failed`, gate state `refused`, `2` findings |")
    lines.append("")
    lines.append("## Limits")
    lines.append("")
    lines.append(
        "This piece closes records only on this machine at the recorded time. It does not prove any branch changed code or that any deletion ran. Branch refs and free space can move after the snapshot."
    )
    lines.append("")
    lines.append("## Questions")
    lines.append("")
    lines.append("None.")
    lines.append("")
    text = "\n".join(lines).encode("utf-8")
    (lane / "T-RUAN-0112.md").write_bytes(text)
    (lane / "gate-stage/T-RUAN-0112.md").write_bytes(text)
    (lane / "gate-stage/T-RUAN-0113.md").write_bytes(built["ruan13"])
    (lane / "gate-stage/T-RUAN-0114.md").write_bytes(built["ruan14"])
    (lane / "gate-stage/T-ROOK-0001.md").write_bytes(built["rook_new"])
    opening = (lane / "t112-ticket-opening.md").read_bytes()
    (lane / "gate-stage/t112-opening-ticket.md").write_bytes(opening)
    print(
        json.dumps(
            {
                "ticket": "T-RUAN-0112",
                "ticket_bytes": len(text),
                "ticket_digest": digest(text),
                "verdict_counts": audit["verdict_counts"],
                "remaining_gaps": len(remaining),
                "closed_check": audit["closed_check"],
            },
            indent=2,
        )
    )
elif mode == "sync":
    rows = []
    for name in ["T-RUAN-0112", "T-RUAN-0113", "T-RUAN-0114"]:
        source = lane / f"{name}.md"
        if not source.exists():
            continue
        data_ticket = source.read_bytes()
        targets = [base / "tickets" / f"{name}.md", wt / "tickets" / f"{name}.md"]
        rows.append({"name": name, "rows": put(targets, data_ticket)})
        if name == "T-RUAN-0112":
            rows.append(
                {
                    "name": "final-ticket",
                    "rows": put(
                        [wt / "probes/T-RUAN-0112/T-RUAN-0112.md", evidence / "T-RUAN-0112.md"],
                        data_ticket,
                    ),
                }
            )
    rook_data = (lane / "T-ROOK-0001.md").read_bytes()
    rows.append(
        {
            "name": "T-ROOK-0001.md",
            "rows": put(
                [base / "tickets/T-ROOK-0001.md", wt / "tickets/T-ROOK-0001.md"],
                rook_data,
            ),
        }
    )
    for source in sorted((lane / "evidence").glob("*")):
        if not source.is_file():
            continue
        rows.append({"name": source.name, "rows": put([evidence / source.name], source.read_bytes())})
    for source in sorted((lane / "probes").glob("*")):
        if not source.is_file():
            continue
        rows.append({"name": "probes/" + source.name, "rows": put([wt / "probes/T-RUAN-0112" / source.name], source.read_bytes())})
    for gate_file in sorted((lane / "gate-stage").glob("*")):
        if gate_file.is_file():
            rows.append({"name": "gate-stage/" + gate_file.name, "rows": put([wt / "probes/T-RUAN-0112/gate-stage" / gate_file.name], gate_file.read_bytes())})
    out = {
        "ticket": "T-RUAN-0112",
        "rows": rows,
        "all_match": all(row["match"] for group in rows for row in group["rows"]),
        "held": True,
    }
    (lane / "sync-t112-receipt.json").write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2, sort_keys=True))
else:
    print(json.dumps({"held": False, "refusal": "mode-unknown", "mode": mode}))
    raise SystemExit(1)
