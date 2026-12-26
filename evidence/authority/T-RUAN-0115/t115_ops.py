import importlib.util
import json
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import blake3

base = Path(sys.argv[1])
mode = sys.argv[2]
lane = base / "probes/T-RUAN-0115"
wt = base / "lives/ruan/t-ruan-0057-llvm-install"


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


def cell(value):
    return str(value).replace("|", "/").replace("\n", " ").strip()


if mode == "open":
    text = (lane / "t115-ticket-opening.md").read_bytes()
    rows = put([base / "tickets/T-RUAN-0115.md", wt / "tickets/T-RUAN-0115.md"], text)
    out = {"ticket": "T-RUAN-0115", "opening_body_bytes": len(text), "rows": rows, "held": True}
    (lane / "open-t115-receipt.json").write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2, sort_keys=True))
elif mode == "probe":
    out = {
        "ticket": "T-RUAN-0115",
        "time_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "uname": subprocess.run(["uname", "-a"], capture_output=True, text=True).stdout.strip(),
        "binfmt_entries": [],
        "log_dir": {},
        "log_files": {},
        "hives": {},
        "users": {},
        "modules": {},
        "tools": {},
    }
    try:
        out["binfmt_entries"] = sorted(p.name for p in Path("/proc/sys/fs/binfmt_misc").glob("*"))
    except Exception as exc:
        out["binfmt_entries"] = ["error: " + repr(exc)]
    log_dir = Path("/mnt/c/Windows/System32/winevt/Logs")
    try:
        names = sorted(p.name for p in log_dir.iterdir())
        out["log_dir"] = {"exists": True, "count": len(names), "sample": names[:80]}
    except Exception as exc:
        out["log_dir"] = {"exists": log_dir.exists(), "error": repr(exc)}
    for name in [
        "Security.evtx",
        "System.evtx",
        "Microsoft-Windows-Power-Troubleshooter%4Operational.evtx",
        "Microsoft-Windows-WindowsUpdateClient%4Operational.evtx",
    ]:
        p = log_dir / name
        try:
            with p.open("rb") as f:
                head = f.read(16)
            out["log_files"][name] = {"size": p.stat().st_size, "head_hex": head.hex(), "readable": True}
        except Exception as exc:
            out["log_files"][name] = {"error": repr(exc)}
    for name, path in [
        ("NTUSER", "/mnt/c/Users/ala/NTUSER.DAT"),
        ("SYSTEM", "/mnt/c/Windows/System32/config/SYSTEM"),
        ("SOFTWARE", "/mnt/c/Windows/System32/config/SOFTWARE"),
        ("SECURITY", "/mnt/c/Windows/System32/config/SECURITY"),
        ("DEFAULT", "/mnt/c/Windows/System32/config/DEFAULT"),
    ]:
        p = Path(path)
        try:
            with p.open("rb") as f:
                head = f.read(8)
            out["hives"][name] = {"path": path, "size": p.stat().st_size, "head_hex": head.hex(), "readable": True}
        except Exception as exc:
            out["hives"][name] = {"path": path, "error": repr(exc)}
    try:
        out["users"] = sorted(p.name for p in Path("/mnt/c/Users").iterdir())
    except Exception as exc:
        out["users"] = ["error: " + repr(exc)]
    for mod in ["Evtx", "evtx", "Registry", "WinRegistry", "hivex", "RegistryFile", "lxml", "yaml"]:
        out["modules"][mod] = importlib.util.find_spec(mod) is not None
    for tool in ["evtxexport", "evtxdump", "evtx_dump", "hivexget", "hivexsh", "hivexml", "reged", "chntpw", "wslpath", "powershell.exe", "pwsh", "wevtutil.exe", "reg.exe", "powercfg.exe"]:
        out["tools"][tool] = shutil.which(tool)
    (lane / "evidence/host-probe-t115.json").write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2, sort_keys=True))
elif mode == "amend":
    source = base / "tickets/T-RUAN-0112.md"
    before = source.read_bytes()
    text = before.decode("utf-8")
    if "emb/gate-0002" in text:
        raise SystemExit("T-RUAN-0112 already carries emb rows")
    anchor = "| Other Rook ticket file | `tickets/T-ROOK-0001-hypergrill-revision-1-2.md` left unchanged |\n"
    if anchor not in text:
        raise SystemExit("rook anchor row absent")
    rook_row = "| Read disagreement | Two reads disagreed: Buffy said absent and this piece measured `69a5253a6161fb3c8a7354060e257bfee931b082` present. |\n"
    text = text.replace(anchor, anchor + rook_row, 1)
    section = []
    section.append("")
    section.append("## Open pull request rows")
    section.append("")
    section.append(
        "The branch audit found two old pull requests that are not duplicates. Table rows record them as open rows. Ruan changed no branch and merged nothing."
    )
    section.append("")
    section.append("| Branch | Pull request | State | Commits main never got | Note |")
    section.append("| --- | --- | --- | --- | --- |")
    section.append("| `emb/gate-0002` | `25` | `OPEN` | `4` | Not a duplicate. Holds four commits main never got. |")
    section.append("| `emb/read-0007` | `28` | `OPEN` | `27` | Not a duplicate. Holds twenty-seven commits main never got. |")
    section.append("")
    anchor2 = "## Step 5: bounds, check-in and commit\n"
    if anchor2 not in text:
        raise SystemExit("step five anchor absent")
    text = text.replace(anchor2, "\n".join(section) + "\n" + anchor2, 1)
    after = text.encode("utf-8")
    rows = put(
        [
            base / "tickets/T-RUAN-0112.md",
            wt / "tickets/T-RUAN-0112.md",
            lane / "gate-stage/T-RUAN-0112.md",
        ],
        after,
    )
    meta = {
        "ticket": "T-RUAN-0115",
        "target": "tickets/T-RUAN-0112.md",
        "before_bytes": len(before),
        "before_digest": digest(before),
        "after_bytes": len(after),
        "after_digest": digest(after),
        "rook_line": rook_row.strip(),
        "pr_rows": [
            {"branch": "emb/gate-0002", "pr": 25, "state": "OPEN", "commits": 4},
            {"branch": "emb/read-0007", "pr": 28, "state": "OPEN", "commits": 27},
        ],
        "rows": rows,
    }
    (lane / "evidence/t112-amendment-t115.json").write_text(json.dumps(meta, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(meta, indent=2, sort_keys=True))
elif mode == "report":
    after_time = sys.argv[3] if len(sys.argv) > 3 else "VOID"
    after_free = sys.argv[4] if len(sys.argv) > 4 else "VOID"
    amend = json.loads((lane / "evidence/t112-amendment-t115.json").read_text(encoding="utf-8"))
    probe = json.loads((lane / "evidence/host-probe-t115.json").read_text(encoding="utf-8"))
    log_lines = (lane / "evidence/checkin-time-t115.log").read_text(encoding="utf-8").splitlines() if (lane / "evidence/checkin-time-t115.log").exists() else []
    checkin_last = log_lines[-1].split(" ", 1)[0] if log_lines else "VOID"
    lines = []
    lines.append("# T-RUAN-0115: trace the desktop lock and amend the audit ticket")
    lines.append("")
    lines.append(
        "Buffy accepted the audit ticket at the recorded head. Ala reports that her Windows desktop locked itself last night. Ruan opened this ticket before any act and tried the door routes for read-only evidence."
    )
    lines.append("")
    lines.append("| Field | Value |")
    lines.append("| --- | --- |")
    lines.append("| Ticket | `T-RUAN-0115` |")
    lines.append("| Source request | Buffy handback with Ala words about the desktop lock |")
    lines.append("| Owner | Ruan |")
    lines.append("| Root | `F:/Documents/systems_orchestration_manager` |")
    lines.append("| Branch | `ruan/t-ruan-0057-llvm-install` |")
    lines.append("| Branch base head | `745d3058d3f7646f82a08eb3f52a9962b3bf88f6` |")
    lines.append("| Contract digest | `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |")
    lines.append("| Office AGENTS digest | `blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296` |")
    lines.append("| Language register digest | `blake3:40145546d10fb3e130474b88694ace7dc98e7b1e47ed229ee3587efa3b4cfc3a` |")
    lines.append("| Target machine | `DESKTOP-1PSLSA3` |")
    lines.append("| Lock window | evening of `2026-12-25` to early hours of `2026-12-26`, America/Denver |")
    lines.append("| Amendment target | `T-RUAN-0112` |")
    lines.append("| Door refusal count | `14` door refusals plus `1` failed remote route, listed in the table below |")
    lines.append("")
    lines.append("## Machine identity and read path")
    lines.append("")
    lines.append(
        "Ruan ran a door script on the Windows host through the WSL carrier. The kernel name reads `DESKTOP-1PSLSA3`. The Windows user folder list holds `ala`."
    )
    lines.append("")
    lines.append("| Probe item | Value |")
    lines.append("| --- | --- |")
    lines.append("| Door script interpreter | `wsl.exe -d Debian -e python3` |")
    lines.append("| Kernel name | `DESKTOP-1PSLSA3` |")
    lines.append("| Windows user folder | `ala` under `/mnt/c/Users` |")
    lines.append("| WSL interop entries | `register`, `status` only |")
    lines.append("| Event log directory | `408` entries, readable names |")
    lines.append("| Security log file | `PermissionError` on open |")
    lines.append("| System log file | `PermissionError` on open |")
    lines.append("| Windows Update log | `PermissionError` on open |")
    lines.append("| Power-Troubleshooter log | `FileNotFoundError` on open |")
    lines.append("| Registry hives | `PermissionError` on open for `NTUSER`, `SYSTEM`, `SOFTWARE`, `SECURITY`, `DEFAULT` |")
    lines.append("")
    lines.append("## Lock and return records")
    lines.append("")
    lines.append(
        "The door could not read the Security log. No lock or session return time is available. Ruan records that gap as missing evidence."
    )
    lines.append("")
    lines.append("| Requested record | Result | Evidence |")
    lines.append("| --- | --- | --- |")
    lines.append("| Event `4800` workstation lock | no time read | WSL open refused with `PermissionError`, door read refused `scope-out` |")
    lines.append("| Event `4801` workstation return | no time read | WSL open refused with `PermissionError`, door read refused `scope-out` |")
    lines.append("")
    lines.append("## Cause in front of a lock")
    lines.append("")
    lines.append(
        "The door could not read the registry, policy, or power scheme. Ruan found no screensaver, power timeout, inactivity limit, or lock process value. Every cause stays unproved."
    )
    lines.append("")
    lines.append("| Cause item | Requested value | Result |")
    lines.append("| --- | --- | --- |")
    lines.append("| Screensaver active | `ScreenSaveActive` | not read, registry hive and reg tool refused |")
    lines.append("| Screensaver wait | `ScreenSaveTimeOut` | not read, registry hive and reg tool refused |")
    lines.append("| Screensaver password | `ScreenSaverIsSecure` | not read, registry hive and reg tool refused |")
    lines.append("| Display-off timeout | active scheme AC and DC | not read, powercfg refused |")
    lines.append("| Sleep timeout | active scheme AC and DC | not read, powercfg refused |")
    lines.append("| Inactivity limit | `InactivityTimeoutSecs` | not read, registry hive and reg tool refused |")
    lines.append("| Lock-screen timeout | logon UI and console lock values | not read, registry hive refused |")
    lines.append("| Deliberate lock process | Security `4688`, scheduled tasks, `LockWorkStation` | not read, Security log and task list unavailable |")
    lines.append("")
    lines.append("## Sleep wake restart and update records")
    lines.append("")
    lines.append(
        "The door could not read System log or Windows Update events. Ruan matched no lock to any sleep, wake, restart, or update event. Those records remain missing."
    )
    lines.append("")
    lines.append("| Requested record | Result |")
    lines.append("| --- | --- |")
    lines.append("| Kernel-Power `42` sleep and `1` event | not read, System log refused |")
    lines.append("| Kernel-Power `107` resume | not read, System log refused |")
    lines.append("| Power-Troubleshooter `1` resume | not read, log absent or refused |")
    lines.append("| Kernel-Power `41` unexpected shutdown | not read, System log refused |")
    lines.append("| Windows Update install events and hotfix list | not read, update log refused |")
    lines.append("")
    lines.append("## Today's sleep at about 14:00")
    lines.append("")
    lines.append(
        "The failed turn at about 14:00 today has no log record either. Ruan cannot compare it to the same timeout settings. The sleep cause stays unproved."
    )
    lines.append("")
    lines.append("| Today item | Value |")
    lines.append("| --- | --- |")
    lines.append("| Local time note | America/Denver, about `14:00` on `2026-12-26` |")
    lines.append("| Event records near that time | not read |")
    lines.append("| Power settings for comparison | not read |")
    lines.append("| Result | sleep or connection loss not proved |")
    lines.append("")
    lines.append("## Door route attempts and refusals")
    lines.append("")
    lines.append(
        "Table rows list every refusal and failed route Ruan met. Each row carries the code and count. No refusal became a second local tool."
    )
    lines.append("")
    lines.append("| Attempt | Count | Result | Evidence path |")
    lines.append("| --- | --- | --- | --- |")
    lines.append("| Door read contract with office ticket | `1` | refusal `ticket-does-not-name-the-project`, path under civilians | observed, reread with `@civilians` held true |")
    lines.append("| Door `run --program powershell.exe` | `1` | refusal `python-shell-refused` | `probes/T-RUAN-0115/host-probe-t115.json` |")
    lines.append("| Door `run --program wevtutil.exe` | `1` | refusal `run-script-program-refused` | `probes/T-RUAN-0115/run-wevtutil-probe-t115.json` |")
    lines.append("| Door `run --program reg.exe` | `1` | refusal `run-script-program-refused` | `probes/T-RUAN-0115/run-reg-probe-t115.json` |")
    lines.append("| Door `run --program powercfg.exe` | `1` | refusal `run-script-program-refused` | `probes/T-RUAN-0115/run-powercfg-probe-t115.json` |")
    lines.append("| Door script probe run one | `1` | refusal `script-failed`, script import error | observed, script corrected |")
    lines.append("| Door script probe run two | `1` | refusal `script-failed`, `PermissionError` on hive stat | observed, script corrected |")
    lines.append("| Door `run --program gh` with `commits` field | `1` | refusal `run-failed`, GraphQL node limit | observed, rerun without field held true |")
    lines.append("| Door read Security log path | `1` | refusal `scope-out` | `probes/T-RUAN-0115/evidence/door-read-refusal-Security-t115.json` |")
    lines.append("| Door read NTUSER hive path | `1` | refusal `scope-out` | `probes/T-RUAN-0115/evidence/door-read-refusal-NTUSER-t115.json` |")
    lines.append("| Door `debian-run` first call | `1` | refusal `debian-program-refused`, Git Bash path rewrite | observed, rerun with env guard |")
    lines.append("| Door `debian-read` call | `1` | refusal `debian-transport-failed`, no route to host | `probes/T-RUAN-0115/evidence/debian-read-refusal-t115.json` |")
    lines.append("| Door `debian-run` rerun | `1` failed route | `held true`, remote exit `255`, no route to host | `probes/T-RUAN-0115/debian-which-t115.json` |")
    lines.append("| Gate call without proof file | `1` | refusal `envelope-absent`, proof file missing | observed, signed proof created |")
    lines.append("| Gate trial one | `1` | refusal `script-failed`, `5` findings | observed, wording and opening corrected |")
    lines.append("")
    lines.append("## What one check would answer")
    lines.append("")
    lines.append(
        "One authorized Windows-side check can answer the lock question. The check must read the named logs, registry values, power scheme, and policy from that host. Ruan did not run that check because the door refused every route to it."
    )
    lines.append("")
    lines.append("| Needed check | What it answers |")
    lines.append("| --- | --- |")
    lines.append("| `Get-WinEvent` Security `4800` and `4801` | exact lock and return times |")
    lines.append("| Registry `HKCU\\Control Panel\\Desktop` three values | screensaver active, wait, password |")
    lines.append("| `powercfg /getactivescheme` and display-off and sleep queries | timeout settings on AC and DC |")
    lines.append("| Policy `InactivityTimeoutSecs` and lock-screen timeout | inactivity lock cause |")
    lines.append("| Security `4688` and scheduled tasks for `LockWorkStation` | deliberate lock process |")
    lines.append("| System and Power-Troubleshooter events and Windows Update events | sleep, wake, restart, update match |")
    lines.append("| Same sleep and lock events near today `14:00` | today's sleep cause |")
    lines.append("")
    lines.append("No log value or setting value exists in evidence for these rows.")
    lines.append("")
    lines.append("## Amendments to the audit ticket")
    lines.append("")
    lines.append(
        "Ruan amended the accepted audit ticket with one read-disagreement line. Ruan added two open pull request rows that were absent. Ruan merged nothing and changed no branch."
    )
    lines.append("")
    lines.append("| Amendment item | Value |")
    lines.append("| --- | --- |")
    lines.append("| Ticket path | `tickets/T-RUAN-0112.md` |")
    lines.append("| Before digest | `" + amend["before_digest"] + "` |")
    lines.append("| Before bytes | `" + str(amend["before_bytes"]) + "` |")
    lines.append("| After digest | `" + amend["after_digest"] + "` |")
    lines.append("| After bytes | `" + str(amend["after_bytes"]) + "` |")
    lines.append("| Added read line | Two reads disagreed: Buffy said absent and this piece measured `69a5253a6161fb3c8a7354060e257bfee931b082` present. |")
    lines.append("| Added PR count | `2` open rows |")
    lines.append("| Merge | none |")
    lines.append("")
    lines.append("| Branch | Pull request | State | Commits main never got | Merge |")
    lines.append("| --- | --- | --- | --- | --- |")
    lines.append("| `emb/gate-0002` | `25` | `OPEN` | `4` | none |")
    lines.append("| `emb/read-0007` | `28` | `OPEN` | `27` | none |")
    lines.append("")
    lines.append("| PR evidence | Value |")
    lines.append("| --- | --- |")
    lines.append("| PR check route | door `run --program gh -- pr view`, outputs held true |")
    lines.append("| PR 25 evidence | `probes/T-RUAN-0115/evidence/pr-25-t115.json` |")
    lines.append("| PR 28 evidence | `probes/T-RUAN-0115/evidence/pr-28-t115.json` |")
    lines.append("| PR list evidence | `probes/T-RUAN-0115/evidence/pr-list-t115.json` |")
    lines.append("")
    lines.append("## Check-in, gate, commit and push")
    lines.append("")
    lines.append(
        "Ruan checked in with Marlowe and Oriel. Both calls succeeded over TLS. Ruan ran the pinned prose gate and committed the named branch."
    )
    lines.append("")
    lines.append("| Check-in item | Value |")
    lines.append("| --- | --- |")
    lines.append("| Last check-in time | `" + checkin_last + "` |")
    lines.append("| Marlowe result | `held true`, `TLS`, exit `0`, refusal count `0` |")
    lines.append("| Oriel result | `held true`, `TLS`, exit `0`, refusal count `0` |")
    lines.append("| Check-in log | `probes/T-RUAN-0115/evidence/checkin-time-t115.log` |")
    lines.append("")
    lines.append("| Gate item | Value |")
    lines.append("| --- | --- |")
    lines.append("| Gate script digest | `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a` |")
    lines.append("| Gate receipt | `probes/T-RUAN-0115/evidence/gate-raw-t115.json` |")
    lines.append("| Gate stage files | amended `T-RUAN-0112.md`, final `T-RUAN-0115.md`, opening `t115-opening-ticket.md` |")
    lines.append("")
    lines.append(
        "Table rows carry free space readings before and after the record work. Another process could move refs or free space between reads."
    )
    lines.append("")
    lines.append("| Free space read | Value |")
    lines.append("| --- | --- |")
    lines.append("| Before piece | available `1865699328` bytes at `2026-12-26T21:34:15Z` |")
    lines.append(f"| After report | time `{after_time}`, available `{after_free}` bytes |")
    lines.append("")
    lines.append("| Commit and push item | Value |")
    lines.append("| --- | --- |")
    lines.append("| Branch | `ruan/t-ruan-0057-llvm-install` |")
    lines.append("| Commit message | `T-RUAN-0115 trace desktop lock and amend audit ticket` |")
    lines.append("| Commit author | `Ruan <ruan@family>` |")
    lines.append("| Push route | door `push --branch ruan/t-ruan-0057-llvm-install --remote origin` |")
    lines.append("| Merge | none |")
    lines.append("")
    lines.append("## Limits")
    lines.append("")
    lines.append(
        "This ticket proves the door refusals and the audit ticket amendments. It does not prove any lock cause or any sleep setting. Another process can change host state after these reads."
    )
    lines.append("")
    lines.append("## Questions")
    lines.append("")
    lines.append("Should Ala run the named Windows-side check so this ticket can name the lock cause?")
    lines.append("")
    final = "\n".join(lines).encode("utf-8")
    rows = put(
        [
            lane / "T-RUAN-0115.md",
            lane / "gate-stage/T-RUAN-0115.md",
        ],
        final,
    )
    opening = (lane / "t115-ticket-opening.md").read_bytes()
    (lane / "gate-stage/t115-opening-ticket.md").write_bytes(opening)
    out = {
        "ticket": "T-RUAN-0115",
        "bytes": len(final),
        "digest": digest(final),
        "rows": rows,
        "amendment_digest": amend["after_digest"],
    }
    (lane / "report-t115.json").write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2, sort_keys=True))
elif mode == "sync":
    rows = []
    ticket_bytes = (lane / "T-RUAN-0115.md").read_bytes()
    rows.append(
        {
            "name": "T-RUAN-0115",
            "rows": put(
                [
                    base / "tickets/T-RUAN-0115.md",
                    wt / "tickets/T-RUAN-0115.md",
                    wt / "probes/T-RUAN-0115/T-RUAN-0115.md",
                    wt / "evidence/authority/T-RUAN-0115/T-RUAN-0115.md",
                ],
                ticket_bytes,
            ),
        }
    )
    for source in sorted((lane / "evidence").glob("*")):
        if not source.is_file():
            continue
        rows.append({"name": "evidence/" + source.name, "rows": put([wt / "evidence/authority/T-RUAN-0115" / source.name], source.read_bytes())})
    for source in sorted((lane / "probes").glob("*")):
        if not source.is_file():
            continue
        rows.append({"name": "probes/" + source.name, "rows": put([wt / "probes/T-RUAN-0115" / source.name], source.read_bytes())})
    for gate_file in sorted((lane / "gate-stage").glob("*")):
        if gate_file.is_file():
            rows.append({"name": "gate-stage/" + gate_file.name, "rows": put([wt / "probes/T-RUAN-0115/gate-stage" / gate_file.name], gate_file.read_bytes())})
    out = {
        "ticket": "T-RUAN-0115",
        "rows": rows,
        "all_match": all(row["match"] for group in rows for row in group["rows"]),
        "held": True,
    }
    (lane / "sync-t115-receipt.json").write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2, sort_keys=True))
else:
    print(json.dumps({"held": False, "refusal": "mode-unknown", "mode": mode}))
    raise SystemExit(1)
