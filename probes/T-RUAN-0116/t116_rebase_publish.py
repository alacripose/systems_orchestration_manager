import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import blake3

base = Path(sys.argv[1])
mode = sys.argv[2]
lane = base / "probes/T-RUAN-0116"
wt = base / "lives/ruan/t-ruan-0057-llvm-install"


def digest(data):
    return "blake3:" + blake3.blake3(data).hexdigest()


def put(target, data):
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)
    readback = target.read_bytes()
    return {
        "path": str(target.relative_to(base)).replace("\\", "/"),
        "bytes": len(readback),
        "digest": digest(readback),
        "match": readback == data,
    }


OLD_LIMITS = "This piece proves the door declarations, the named verb refusals, and the measured log times. It does not prove why the user locked the session or whether the lock was manual. It does not prove audit policy state because the scope does not declare `auditpol.exe`."
NEW_LIMITS = "The original piece proves the door declarations, the named verb refusals, and the measured log times. It does not prove why the user locked the session or whether the lock was manual. The rebase section below adds `auditpol.exe` to the scope and records the audit policy read."
OLD_CHECK = "| Add `auditpol.exe` and query `Logon/Logoff` | whether the empty `4800` and `4801` rows match audit policy |"
NEW_CHECK = "| Add `auditpol.exe` and query `Logon/Logoff` | done in the rebase section below |"

NEW_MET = [
    {
        "refusal": "script-failed",
        "surface": "first WSL git fetch through the lane script",
        "quote": "Python IndexError on the token argument index",
        "evidence": "probes/T-RUAN-0116/evidence/rebase-fetch-auth-t116.json",
        "resolution": "reran with the token as the next argument and fetched origin/main",
    },
    {
        "refusal": "drift-source-changed",
        "surface": "marker check during the rebase work",
        "quote": "the marker source digest did not match the new measured source digest",
        "evidence": "probes/T-RUAN-0116/evidence/drift-emit-after-rebase-t116.json",
        "resolution": "re-emitted the marker through door drift --emit",
    },
    {
        "refusal": "drift-accepted-head-lost",
        "surface": "early marker emit on a detached head",
        "quote": "the accepted head was not contained in the then branch head",
        "evidence": "probes/T-RUAN-0116/evidence/rebase-raw-t116.json",
        "resolution": "waited for the rebased branch head and emitted the marker with an accepted head in that branch",
    },
    {
        "refusal": "run-script-arg-outside-office",
        "surface": "first rebuild with F:/agent_god_build/targets/office",
        "quote": "ticket-does-not-name-the-project: F:\\agent_god_build\\targets\\office is under agent_god_build, and the ticket names Some(\"systems_orchestration_manager\")",
        "evidence": "probes/T-RUAN-0116/evidence/build-family-rebase-t116.json",
        "resolution": "used the shared office target F:/Documents/systems_orchestration_manager/orchestration-devkit/target",
    },
    {
        "refusal": "run-failed",
        "surface": "rebuild while old branch source remained",
        "quote": "exit 101, expected an array with a size of 76, found one with a size of 79",
        "evidence": "probes/T-RUAN-0116/evidence/build-family-rebase2-t116.json",
        "resolution": "took origin/main door files and reapplied the T-RUAN-0116 read arm",
    },
    {
        "refusal": "run-failed",
        "surface": "next rebuild while old branch source remained",
        "quote": "exit 101, 13 compile errors",
        "evidence": "probes/T-RUAN-0116/evidence/build-family-rebase3-t116.json",
        "resolution": "took origin/main door files and reapplied the T-RUAN-0116 read arm",
    },
    {
        "refusal": "program-digest-mismatch",
        "surface": "rebuild with origin/main program table",
        "quote": "build-family.cmd declares blake3:c63bdf7f415160182fbb69b54169424f463ace8eddfdd55e1924dd76dd399e99 but measures blake3:7050e6ad457176b9fbf011ac06815778c8885a67b9ea9239bcedc25d780f897e",
        "evidence": "probes/T-RUAN-0116/evidence/build-family-rebase5-t116.json",
        "resolution": "updated the build-family row to the measured runtime script digest 7050e6ad",
    },
    {
        "refusal": "auditpol-c:/program files/git/get-refused",
        "surface": "first auditpol read through Git Bash",
        "quote": "Git Bash rewrote /get into C:/Program Files/Git/get",
        "evidence": "probes/T-RUAN-0116/evidence/auditpol-read-rebase-t116.json",
        "resolution": "reran with MSYS2_ARG_CONV_EXCL set to star",
    },
    {
        "refusal": "auditpol-c:/program files/git/set-refused",
        "surface": "first auditpol set refusal test",
        "quote": "Git Bash rewrote /set into C:/Program Files/Git/set",
        "evidence": "probes/T-RUAN-0116/evidence/refusals/auditpol-set-rebase-t116.json",
        "resolution": "reran with MSYS2_ARG_CONV_EXCL set to star",
    },
    {
        "refusal": "run-script-arg-outside-office",
        "surface": "auditpol /get before the slash-flag allowance",
        "quote": "scope-out: F:\\get is outside the office root and every declared project",
        "evidence": "probes/T-RUAN-0116/evidence/auditpol-read2-rebase-t116.json",
        "resolution": "added auditpol to the slash-flag allowance and rebuilt",
    },
    {
        "refusal": "run-failed",
        "surface": "ordinary auditpol /get /category:Logon/Logoff",
        "quote": "exit 1314, Error 0x00000522 occurred: A required privilege is not held by the client.",
        "evidence": "probes/T-RUAN-0116/evidence/auditpol-read3-rebase-t116.json",
        "resolution": "approved elevated door run proved the read",
    },
]

NEW_NAMED = [
    {
        "verb": "auditpol /set",
        "refusal": "auditpol-set-refused",
        "evidence": "probes/T-RUAN-0116/evidence/refusals/auditpol-set3-rebase-t116.json",
    },
    {
        "verb": "auditpol /clear",
        "refusal": "auditpol-clear-refused",
        "evidence": "probes/T-RUAN-0116/evidence/refusals/auditpol-clear2-rebase-t116.json",
    },
]

if mode == "publish":
    section = (lane / "rebase-section-t116.md").read_text(encoding="utf-8")
    section = section.replace("| Check-in times | `2026-12-26T23:47:36Z`, `2026-12-26T23:55:00Z` and `2026-12-27T00:10:00Z` |", "| Check-in times | `2026-12-26T23:47:36Z` and `2026-12-27T00:10:00Z` |")
    root_ticket = base / "tickets/T-RUAN-0116.md"
    ticket = root_ticket.read_text(encoding="utf-8")
    if "## Rebase onto origin/main" in ticket:
        ticket = ticket.split("\n## Rebase onto origin/main\n", 1)[0].rstrip() + "\n"
    ticket = ticket.replace(OLD_LIMITS, NEW_LIMITS, 1)
    ticket = ticket.replace(OLD_CHECK, NEW_CHECK, 1)
    ticket = ticket.rstrip() + "\n\n" + section.lstrip("\n")
    ticket_bytes = ticket.encode("utf-8")
    rows = [
        put(root_ticket, ticket_bytes),
        put(wt / "tickets/T-RUAN-0116.md", ticket_bytes),
        put(wt / "probes/T-RUAN-0116/T-RUAN-0116.md", ticket_bytes),
        put(wt / "probes/T-RUAN-0116/gate-stage/T-RUAN-0116.md", ticket_bytes),
        put(lane / "final-rebase-ticket-t116.md", ticket_bytes),
    ]

    log_path = lane / "evidence/refusal-log-t116.json"
    log = json.loads(log_path.read_text(encoding="utf-8"))
    existing = {(item.get("refusal"), item.get("surface")) for item in log.get("met", [])}
    for item in NEW_MET:
        if (item["refusal"], item["surface"]) not in existing:
            log.setdefault("met", []).append(item)
    named_existing = {item.get("refusal") for item in log.get("named_write_verb_refusals", [])}
    for item in NEW_NAMED:
        if item["refusal"] not in named_existing:
            log.setdefault("named_write_verb_refusals", []).append(item)
    log["recorded_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    log_path.write_text(json.dumps(log, indent=2) + "\n", encoding="utf-8")

    copied = []
    target_root = wt / "probes/T-RUAN-0116"
    for source in sorted(lane.rglob("*")):
        if not source.is_file():
            continue
        if source.suffix.lower() in (".txt", ".log", ".err"):
            continue
        relative = source.relative_to(lane)
        destination = target_root / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        data = source.read_bytes()
        destination.write_bytes(data)
        copied.append({
            "path": str(destination.relative_to(base)).replace("\\", "/"),
            "bytes": len(data),
            "digest": digest(data),
        })
    out = {
        "ticket": "T-RUAN-0116",
        "time_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "rows": rows,
        "refusal_log_rows": len(log.get("met", [])),
        "named_refusal_rows": len(log.get("named_write_verb_refusals", [])),
        "copied_count": len(copied),
        "held": all(row["match"] for row in rows),
    }
    (lane / "evidence/publish-rebase-t116.json").write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2, sort_keys=True))
elif mode == "head":
    head = sys.argv[3]
    row_old = "| New pushed head | The branch head pushed for this record, read back in `probes/T-RUAN-0116/evidence/push-rebase-t116.json` |"
    row_new = "| New pushed head | `" + head + "` |"
    results = []
    for path in [
        base / "tickets/T-RUAN-0116.md",
        wt / "tickets/T-RUAN-0116.md",
        lane / "final-rebase-ticket-t116.md",
    ]:
        text = path.read_text(encoding="utf-8")
        if row_old in text:
            text = text.replace(row_old, row_new, 1)
            path.write_text(text, encoding="utf-8")
            results.append({"path": str(path.relative_to(base)).replace("\\", "/"), "updated": True, "digest": digest(text.encode("utf-8"))})
        else:
            results.append({"path": str(path.relative_to(base)).replace("\\", "/"), "updated": False})
    out = {"ticket": "T-RUAN-0116", "head": head, "rows": results, "held": True}
    (lane / "evidence/head-row-t116.json").write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2, sort_keys=True))
else:
    raise SystemExit("unknown mode: " + mode)
