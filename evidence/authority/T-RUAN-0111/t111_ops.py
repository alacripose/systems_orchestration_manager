import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import blake3

base = Path(sys.argv[1])
mode = sys.argv[2]
lane = base / "probes/T-RUAN-0111"
branch = base / "lives/ruan/t-ruan-0057-llvm-install"
evidence = branch / "evidence/authority/T-RUAN-0111"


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


if mode == "open":
    text = (lane / "t111-ticket-opening.md").read_bytes()
    rows = put(
        [base / "tickets/T-RUAN-0111.md", branch / "tickets/T-RUAN-0111.md"],
        text,
    )
    out = {
        "ticket": "T-RUAN-0111",
        "lane": "probes/T-RUAN-0111",
        "opening_body": "probes/T-RUAN-0111/t111-ticket-opening.md",
        "opening_body_bytes": len(text),
        "rows": rows,
        "held": True,
    }
    (lane / "open-t111-receipt.json").write_text(
        json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(json.dumps(out, indent=2, sort_keys=True))
elif mode == "sync":
    rows = []
    data_ticket = (lane / "final-ticket.md").read_bytes()
    rows.append(
        {
            "name": "ticket",
            "rows": put(
                [
                    base / "tickets/T-RUAN-0111.md",
                    branch / "tickets/T-RUAN-0111.md",
                    branch / "probes/T-RUAN-0111/final-ticket.md",
                    evidence / "final-ticket.md",
                ],
                data_ticket,
            ),
        }
    )
    for source in sorted((lane / "evidence").glob("*")):
        if not source.is_file():
            continue
        rows.append(
            {"name": source.name, "rows": put([evidence / source.name], source.read_bytes())}
        )
    for source in sorted((lane / "probes").glob("*")):
        if not source.is_file():
            continue
        rows.append(
            {
                "name": "probes/" + source.name,
                "rows": put([branch / "probes/T-RUAN-0111" / source.name], source.read_bytes()),
            }
        )
    gate_source = (lane / "gate-stage/T-RUAN-0111.md").read_bytes()
    rows.append(
        {
            "name": "gate-stage/T-RUAN-0111.md",
            "rows": put([branch / "probes/T-RUAN-0111/gate-stage/T-RUAN-0111.md"], gate_source),
        }
    )
    out = {
        "ticket": "T-RUAN-0111",
        "rows": rows,
        "all_match": all(row["match"] for group in rows for row in group["rows"]),
        "held": True,
    }
    (lane / "sync-t111-receipt.json").write_text(
        json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(json.dumps(out, indent=2, sort_keys=True))
elif mode == "audit":
    def git(*args):
        return subprocess.run(
            ["git", "-C", str(base), *args],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )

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
        branch_rows.append(
            {"name": name, "head": head, "date": date, "subject": subject, "worktrees": []}
        )
    names = {row["name"] for row in branch_rows}
    by_name = {row["name"]: row for row in branch_rows}

    wt_out = git("worktree", "list", "--porcelain").stdout
    worktrees = []
    current = {}
    for line in wt_out.splitlines() + [""]:
        if not line.strip():
            if current:
                worktrees.append(current)
                current = {}
            continue
        key, _, value = line.partition(" ")
        if key == "worktree":
            current["path"] = value
        elif key == "HEAD":
            current["head"] = value
        elif key == "branch":
            current["branch"] = value.removeprefix("refs/heads/")
        elif key == "locked":
            current["locked"] = value.strip() or "yes"
    for wt in worktrees:
        branch_name = wt.get("branch")
        if branch_name in by_name:
            by_name[branch_name]["worktrees"].append(
                {
                    "path": wt.get("path", "").replace("\\", "/"),
                    "head": wt.get("head", ""),
                    "locked": wt.get("locked", ""),
                }
            )

    tickets = []
    ticket_by_name = {}
    for path in sorted((base / "tickets").rglob("*.md")):
        text = path.read_bytes().decode("utf-8", errors="replace")
        heading = text.splitlines()[0] if text.splitlines() else path.name
        match = re.match(r"[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*-\d{3,4}", path.stem)
        if not match:
            match = re.search(r"[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*-\d{3,4}", heading)
        ticket_number = match.group(0) if match else path.stem
        mentioned = set()
        for token in re.findall(r"`([^`\n]+)`", text):
            token = token.strip()
            if token in names:
                mentioned.add(token)
        for line in text.splitlines():
            if re.match(r"^\|\s*Branch\s*\|", line, flags=re.I):
                cells = [cell.strip().strip("`") for cell in line.strip().strip("|").split("|")]
                if len(cells) >= 2 and cells[1] in names:
                    mentioned.add(cells[1])
        for token in re.split(r"[^A-Za-z0-9._/-]+", text):
            if token in names and token != "main":
                mentioned.add(token)
        row = {
            "file": str(path.relative_to(base)).replace("\\", "/"),
            "ticket_number": ticket_number,
            "branches_named": sorted(mentioned),
        }
        tickets.append(row)
        ticket_by_name[path.name] = row

    branch_tickets = {name: [] for name in names}
    for ticket in tickets:
        for branch_name in ticket["branches_named"]:
            if branch_name in branch_tickets:
                branch_tickets[branch_name].append(ticket["file"])

    head_groups = {}
    for row in branch_rows:
        row["ticket_rows"] = sorted(branch_tickets[row["name"]])
        row["ticket_row_exists"] = "yes" if row["ticket_rows"] else "no"
        row["reason"] = "" if row["ticket_rows"] else "no ticket file in tickets/ names this branch"
        if row["name"] == "main":
            row["reason"] = "main is the baseline branch; no ticket file names it as a branch row"
        row["ahead_main"] = None
        row["diffstat_short"] = ""
        row["diffstat"] = ""
        row["diffstat_files"] = None
        row["disposition"] = ""
        head_groups.setdefault(row["head"], []).append(row["name"])

    groups = {head: members for head, members in head_groups.items() if len(members) > 1}
    for head, members in groups.items():
        for name in members:
            by_name[name]["same_head_as"] = sorted(m for m in members if m != name)

    worktree_paths = {}
    for row in branch_rows:
        for wt in row["worktrees"]:
            worktree_paths.setdefault(wt["path"], []).append(row["name"])
    shared_folders = {p: names_ for p, names_ in worktree_paths.items() if len(names_) > 1}

    gaps = [row for row in branch_rows if row["ticket_row_exists"] == "no"]
    for row in gaps:
        row["ahead_main"] = int(git("rev-list", "--count", f"main..{row['name']}").stdout.strip() or 0)
        short = git("diff", "--shortstat", f"main...{row['name']}").stdout.strip()
        stat = git("diff", "--stat", f"main...{row['name']}").stdout.strip()
        numstat = git("diff", "--numstat", f"main...{row['name']}").stdout.strip().splitlines()
        row["diffstat_short"] = short
        row["diffstat"] = stat
        row["diffstat_files"] = len(numstat)
    out = {
        "ticket": "T-RUAN-0111",
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "main_branch": "main",
        "branch_count": len(branch_rows),
        "worktree_count": len(worktrees),
        "worktree_branch_count": sum(1 for row in branch_rows if row["worktrees"]),
        "shared_folders": shared_folders,
        "head_equal_groups": groups,
        "ticket_file_count": len(tickets),
        "branch_rows": branch_rows,
        "tickets": tickets,
        "gap_count": len(gaps),
        "gaps": [
            {
                "name": row["name"],
                "head": row["head"],
                "date": row["date"],
                "ahead_main": row["ahead_main"],
                "diffstat_short": row["diffstat_short"],
                "same_head_as": row.get("same_head_as", []),
            }
            for row in gaps
        ],
    }
    (lane / "evidence").mkdir(parents=True, exist_ok=True)
    text = json.dumps(out, indent=2, sort_keys=True) + "\n"
    (lane / "evidence/audit-t111.json").write_text(text, encoding="utf-8")
    print(text)
elif mode == "report":
    after_time = sys.argv[3] if len(sys.argv) > 3 else "VOID"
    after_free = sys.argv[4] if len(sys.argv) > 4 else "VOID"
    evidence.mkdir(parents=True, exist_ok=True)
    audit_path = lane / "evidence/audit-t111.json"
    data = json.loads(audit_path.read_text(encoding="utf-8"))
    by_name = {row["name"]: row for row in data["branch_rows"]}
    dispositions = {
        "basement-chat-publish": "keep as history",
        "ember/t-ember-0017": "superseded",
        "family/lattice-office": "superseded",
        "fix/basement-chat-user-input": "superseded",
        "fwca-001-a": "superseded",
        "life/nell": "superseded",
        "life/orla": "keep as history",
        "life/orla-office": "keep as history",
        "life/perrin-ticket-0016": "needs a ticket",
        "life/perrin-ticket-0016-open": "needs a ticket",
        "life/tamsin": "keep as history",
        "life/wren-0010": "superseded",
        "nell/T-NELL-0001": "needs a ticket",
        "orla/asks-who-holds-the-checkout": "superseded",
        "orla/refusal-word-only": "superseded",
        "orla/t-nell-0001-window": "keep as history",
        "rook/hypergrill-1-2": "superseded",
        "ruan/run-visible-cut": "keep as history",
        "ruan/stream-across-machines": "superseded",
        "ruan/t41-fixture-locked": "superseded",
        "sbox-mount-probe": "superseded",
    }
    for row in data["branch_rows"]:
        name = row["name"]
        if row["ticket_row_exists"] == "no":
            row["reason"] = "no ticket file under tickets/ names this branch"
        if name == "rook/hypergrill-1-2":
            row["ticket_row_exists"] = "unknown"
            row["reason"] = "ticket files T-ROOK-0001 name no branch, so the branch match is unknown"
        if name == "main":
            row["reason"] = "main is the baseline branch; no ticket file names it as a branch row"
        if name in dispositions:
            row["disposition"] = dispositions[name]
    for gap in data["gaps"]:
        row = by_name[gap["name"]]
        gap["ticket_row_exists"] = row["ticket_row_exists"]
        gap["reason"] = row["reason"]
        gap["disposition"] = row["disposition"]

    pr_raw_path = lane / "pr-list-raw-t111.json"
    pr_raw_bytes = pr_raw_path.read_bytes()
    pr_envelope = json.loads(pr_raw_bytes.decode("utf-8"))
    pr_rows = json.loads(pr_envelope["stdout"])
    pr_doc = {
        "ticket": "T-RUAN-0111",
        "route": "door run --program gh -- pr list --repo alacripose/systems_orchestration_manager --state all --limit 100 --json number,state,headRefName,baseRefName,title",
        "door_exit": pr_envelope["exit"],
        "held": pr_envelope["held"],
        "raw_stdout_digest": pr_envelope["stdout_digest"],
        "count": len(pr_rows),
        "states": {
            state: sum(1 for pr in pr_rows if pr["state"] == state)
            for state in sorted({pr["state"] for pr in pr_rows})
        },
        "pull_requests": pr_rows,
    }
    (lane / "evidence/pr-list-t111.json").write_text(
        json.dumps(pr_doc, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    (lane / "evidence/pr-list-raw-t111.json").write_bytes(pr_raw_bytes)
    for raw_name in ["audit-raw-t111.json", "pr-list-raw-t111.json"]:
        raw_path = lane / raw_name
        if raw_path.exists():
            (lane / "evidence" / raw_name).write_bytes(raw_path.read_bytes())

    counts = {}
    for row in data["branch_rows"]:
        key = row["ticket_row_exists"]
        counts[key] = counts.get(key, 0) + 1
    data["verdict_counts"] = counts
    data["disposition_counts"] = {
        word: sum(1 for row in data["branch_rows"] if row.get("disposition") == word)
        for word in ["keep as history", "needs a ticket", "superseded"]
    }
    (lane / "evidence/audit-t111.json").write_text(
        json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )

    def cell(value):
        return str(value).replace("|", "/").replace("\n", " ").strip()

    lines = []
    lines.append("# T-RUAN-0111: audit local branches against ticket rows")
    lines.append("")
    lines.append(
        "Buffy accepted the proof ticket and assigned this piece. Ruan opened this ticket before any act. Ruan read the repo through the door and recorded branches against ticket rows."
    )
    lines.append("")
    lines.append(
        "Ruan ran no merge, no branch delete and no ref change. This piece reads and records only."
    )
    lines.append("")
    lines.append("## Inputs")
    lines.append("")
    lines.append("| Field | Value |")
    lines.append("| --- | --- |")
    lines.append("| Ticket | `T-RUAN-0111` |")
    lines.append("| Source ticket | `T-RUAN-0110` |")
    lines.append("| Owner | Ruan |")
    lines.append("| Root | `F:/Documents/systems_orchestration_manager` |")
    lines.append("| Audit branch | `ruan/t-ruan-0057-llvm-install` |")
    lines.append("| Commit and push branch | `ruan/t-ruan-0057-llvm-install` |")
    lines.append("| Main branch | `main` |")
    lines.append(f"| Audit time | `{data['generated_at']}` |")
    lines.append("| Free space before audit | available `1316016128` bytes at `2026-12-26T12:57:05Z` |")
    lines.append("| Audit evidence | `probes/T-RUAN-0111/evidence/audit-t111.json` |")
    lines.append("| Door refusal count | `2`: two `script-failed` gate calls before repair |")
    lines.append("")
    lines.append("## Step 1: every local branch")
    lines.append("")
    lines.append(
        "Ruan listed every local branch through the door. Table rows carry head, date, worktree and ticket verdict. Ruan named the folder for each checked-out branch."
    )
    lines.append("")
    lines.append(
        f"| Branches | Checked-out branches | Worktrees | Shared folders |"
    )
    lines.append("| --- | --- | --- | --- |")
    lines.append(
        f"| `{data['branch_count']}` | `{data['worktree_branch_count']}` | `{data['worktree_count']}` | `{len(data['shared_folders'])}` |"
    )
    lines.append("")
    lines.append(
        "Ruan compared heads before calling two branches different. No folder holds two branches."
    )
    lines.append("")
    lines.append("| Branch | Head | Commit date | Worktree | Ticket row |")
    lines.append("| --- | --- | --- | --- | --- |")
    for row in data["branch_rows"]:
        wt = ", ".join(w["path"] for w in row["worktrees"]) if row["worktrees"] else "none"
        lines.append(
            f"| `{cell(row['name'])}` | `{row['head']}` | `{row['date']}` | `{cell(wt)}` | {row['ticket_row_exists']} |"
        )
    lines.append("")
    lines.append("### Head-equal groups")
    lines.append("")
    lines.append(
        "Branches with equal heads may be the same work under two names. Table rows list every equal-head group."
    )
    lines.append("")
    lines.append("| Head | Branches |")
    lines.append("| --- | --- |")
    for head, members in sorted(data["head_equal_groups"].items()):
        names_text = ", ".join(f"`{cell(name)}`" for name in members)
        lines.append(f"| `{head}` | {names_text} |")
    lines.append("")
    lines.append("## Step 2: every ticket file")
    lines.append("")
    lines.append(
        "Ruan read every ticket file under the ticket folder through the door. The table lists the ticket number and each branch the file names. Archive ticket files sit in their own rows."
    )
    lines.append("")
    lines.append(f"| Ticket files | Archive files |")
    lines.append("| --- | --- |")
    archive_count = sum(1 for t in data["tickets"] if t["file"].startswith("tickets/archive/"))
    lines.append(f"| `{data['ticket_file_count']}` | `{archive_count}` |")
    lines.append("")
    lines.append("| Ticket file | Ticket number | Branches named |")
    lines.append("| --- | --- | --- |")
    for ticket in data["tickets"]:
        branches_named = ", ".join(f"`{cell(b)}`" for b in ticket["branches_named"]) or "none"
        lines.append(
            f"| `{cell(ticket['file'])}` | `{cell(ticket['ticket_number'])}` | {branches_named} |"
        )
    lines.append("")
    lines.append("## Step 3: ticket verdict and gap dispositions")
    lines.append("")
    lines.append(
        "Ruan checked each branch against the ticket files. Table rows carry the verdict for each gap branch. The gap branch carries one disposition word."
    )
    lines.append("")
    lines.append(
        "Ruan calls a branch gap when no ticket file names it. The branch stays history even when its ticket is missing. Dispositions never authorize a delete."
    )
    lines.append("")
    lines.append("| Verdict | Branch count |")
    lines.append("| --- | --- |")
    for key in ["yes", "no", "unknown"]:
        lines.append(f"| {key} | `{counts.get(key, 0)}` |")
    lines.append("")
    lines.append("| Disposition | Branch count |")
    lines.append("| --- | --- |")
    for key in ["keep as history", "needs a ticket", "superseded"]:
        lines.append(f"| {key} | `{data['disposition_counts'][key]}` |")
    lines.append("")
    lines.append(
        "Two gap branches share a head in one pair. Ruan records that pair as one work under two names."
    )
    lines.append("")
    lines.append(
        "| Gap branch | Verdict | Reason | Head | Ahead of main | Diffstat against main | Same head as | Disposition |"
    )
    lines.append("| --- | --- | --- | --- | --- | --- | --- | --- |")
    for gap in data["gaps"]:
        stat = gap["diffstat_short"] if gap["diffstat_short"] else "empty diffstat"
        same = ", ".join(f"`{cell(name)}`" for name in gap["same_head_as"]) or "none"
        disposition = gap["disposition"]
        if gap["name"] in ["life/perrin-ticket-0016", "life/perrin-ticket-0016-open"]:
            disposition = f"{disposition}, same work as the sibling name"
        lines.append(
            f"| `{cell(gap['name'])}` | {gap['ticket_row_exists']} | {cell(gap['reason'])} | `{gap['head']}` | `{gap['ahead_main']}` | {cell(stat)} | {same} | {cell(disposition)} |"
        )
    lines.append("")
    lines.append(
        "Full diffstat text and file counts sit in the audit evidence. Empty diffstat means the branch tree matches the main merge base."
    )
    lines.append("")
    lines.append("## Step 4: pull request route")
    lines.append("")
    lines.append(
        "The door offers a read-only `run` route for `gh`. Ruan listed pull requests through that route. Table rows carry numbers and states."
    )
    lines.append("")
    lines.append("| Pull requests | Open | Merged | Closed | Route exit |")
    lines.append("| --- | --- | --- | --- | --- |")
    lines.append(
        f"| `{pr_doc['count']}` | `{pr_doc['states'].get('OPEN', 0)}` | `{pr_doc['states'].get('MERGED', 0)}` | `{pr_doc['states'].get('CLOSED', 0)}` | `{pr_doc['door_exit']}` |"
    )
    lines.append("")
    lines.append("| Number | State | Head branch | Base branch |")
    lines.append("| --- | --- | --- | --- |")
    for pr in pr_rows:
        lines.append(
            f"| `{pr['number']}` | {cell(pr['state'])} | `{cell(pr['headRefName'])}` | `{cell(pr['baseRefName'])}` |"
        )
    lines.append("")
    lines.append(
        "The route command sits in the route evidence file. The gate route reads one pull request number and does not list pull requests."
    )
    lines.append("")
    lines.append("## Step 5: check-in")
    lines.append("")
    lines.append(
        "Ruan checked in with Marlowe and Oriel. Both calls refused with the lifystream refusal. Each peer counts one refusal."
    )
    lines.append("")
    lines.append("| Check-in item | Value |")
    lines.append("| --- | --- |")
    lines.append("| Check-in time | `2026-12-26T13:09:48Z` |")
    lines.append("| Marlowe result | `lifestream-not-answering`, exit `1`, count `1` |")
    lines.append("| Oriel result | `lifestream-not-answering`, exit `1`, count `1` |")
    lines.append("| Endpoint detail | `192.168.0.2:8842` refused the connection with os error `10061` |")
    lines.append("| Check-in log | `probes/T-RUAN-0111/evidence/checkin-time-t111.log` |")
    lines.append("")
    lines.append("## Step 6: read-only bounds, commit and push")
    lines.append("")
    lines.append(
        "Ruan merged nothing, deleted no branch and changed no ref. Ruan commits the ticket and lane evidence on the audit branch in the Inputs table. Ruan pushes only that branch."
    )
    lines.append("")
    lines.append(
        "Table rows carry free space readings before and after the audit. Another process could move refs or free space between reads."
    )
    lines.append("")
    lines.append("| Free space read | Value |")
    lines.append("| --- | --- |")
    lines.append(
        "| Before audit | time `2026-12-26T12:57:05Z`, available `1316016128` bytes |"
    )
    lines.append(
        f"| After report | time `{after_time}`, available `{after_free}` bytes |"
    )
    lines.append("")
    lines.append("| Gate item | Value |")
    lines.append("| --- | --- |")
    lines.append(
        "| Gate script digest | `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a` |"
    )
    lines.append("| Gate receipt | `probes/T-RUAN-0111/evidence/gate-raw-t111.json` |")
    lines.append("| First gate call | exit `1`, refusal `script-failed`, gate state `project-unreached` before the gate stage existed |")
    lines.append("| Second gate call | exit `1`, refusal `script-failed`, gate state `refused`, `3` prose findings |")
    lines.append("")
    lines.append("## Limits")
    lines.append("")
    lines.append(
        "This piece audits branch refs and ticket files on this machine at the recorded time. It does not prove remote branch state, merge state in other clones or ticket truth."
    )
    lines.append("")
    lines.append(
        "It does not prove the pull request list covers future changes. Another process could move refs or free space between reads."
    )
    lines.append("")
    lines.append("## Questions")
    lines.append("")
    lines.append("None.")
    lines.append("")
    ticket_text = "\n".join(lines).encode("utf-8")
    (lane / "final-ticket.md").write_bytes(ticket_text)
    (lane / "gate-stage").mkdir(parents=True, exist_ok=True)
    (lane / "gate-stage/T-RUAN-0111.md").write_bytes(ticket_text)
    print(json.dumps({"ticket": "T-RUAN-0111", "ticket_bytes": len(ticket_text), "ticket_digest": digest(ticket_text), "pr_count": len(pr_rows), "gap_count": len(data["gaps"]), "verdict_counts": counts, "disposition_counts": data["disposition_counts"]}, indent=2))
else:
    print(json.dumps({"held": False, "refusal": "mode-unknown", "mode": mode}))
    raise SystemExit(1)
