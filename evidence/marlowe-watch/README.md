# Marlowe watch record

This record keeps Marlowe's Basement Chat turns from Debian at the office address in the block below.

The PWA discards old history from its page. The live store held only part of Marlowe's history on capture day.

A pre-purge backup held the old turns that the live store discarded. The record merges both sources and keeps every turn verbatim.

## Read path

Ruan can open the main file at this office path:

```text
F:/Documents/systems_orchestration_manager/lives/ruan/marlowe-watch/evidence/marlowe-watch/turns.jsonl
```

The main file digest after pull three:

```text
blake3:063cd70d4f569293d2cd06236c7b2e789be740c8f5e2e82362c27edacb299473
```

The file line count and byte size:

```text
lines: 356
bytes: 2545691
```

The record directory:

```text
F:/Documents/systems_orchestration_manager/lives/ruan/marlowe-watch/evidence/marlowe-watch/
```

The directory holds these files:

```text
turns.jsonl             turn versions, all verbatim
collab.jsonl            collab rows, all verbatim
marlowe-declaration.md  Marlowe's consent declaration, verbatim
sources.json            source paths, sizes, times and digests
state.json              pull cursor, counts and digests
pull-log.jsonl          pull receipts
README.md               this guide
DAILY-WATCH.md          daily pull guide
```

The file digests at commit time:

```text
turns.jsonl             blake3:063cd70d4f569293d2cd06236c7b2e789be740c8f5e2e82362c27edacb299473
collab.jsonl            blake3:b9f9c26c2ff3b321bd48382c690a75fc4ff99e8e3510ee01f029adff2bd93563
marlowe-declaration.md  blake3:54dd8e02625eddf085e85af5e8bcbab7e8ec49693dc71d38310c94df62c25fa3
sources.json            blake3:ba8755ce5e7f7f267f9f90c2c2de5aa6a876e545195f9f70965ea25b17cb06d2
state.json              blake3:ea6c31b97fd857acfe3f724591c6f988fb653ab02118ad06a289d8b9f797e93a
pull-log.jsonl          blake3:e6a6d8aa444539214be5362ccc646b0f2073c406a819e3cdf35575d79506828f
DAILY-WATCH.md          blake3:3c67f594690deb2aedce0ec666d7c7ae8241495081ed189afcde31d5b9d8952a
```

Ruan can read the main file through the door from the office root:

```bash
cd F:/Documents/systems_orchestration_manager
export DEVKIT_ROOT='F:/Documents/systems_orchestration_manager'
export DEVKIT_MARKER='F:/Documents/systems_orchestration_manager/lives/ruan/build/devkit-marker-office-working.json'
./orchestration-devkit/target/release/devkit-example.exe read \
  --path lives/ruan/marlowe-watch/evidence/marlowe-watch/turns.jsonl \
  --ticket 'T-RUAN-0019 agents=blake3:44d18e7577cec3d5ebe360d72282973c58b8fa8b6a323cd3f4a0b496e20cb8c4@systems_orchestration_manager'
```

That ticket digest matches `lives/ruan/marlowe-watch/AGENTS.md`. After a merge, run `devkit-example hash AGENTS.md` at the new checkout and use that digest.

Each turn line holds these fields:

- `source` names the Debian host, database and table.
- `source_path` holds the exact source database path.
- `source_row` holds the source turn id.
- `time` holds the source creation and update times.
- `row` holds the full source row with every column, verbatim.
- `row_digest` holds the BLAKE3 digest of the compact UTF-8 JSON of `row`.
- `fidelity` reads `verbatim` on every line.
- `source_snapshot` holds the BLAKE3 digest, byte size and mtime of the source database at capture.

No line reads `normalized` or `redacted`. Tool events, messages and service logs stay in the source store. I read and listed them, but this record copies only turns and collab rows.

## Source paths

I read or listed every path through the devkit door.

```text
PWA live store              /srv/basement-chat/data/chat.db
PWA tables copied           turns, collab
PWA pre-purge backup        /srv/basement-chat/data/backups/chat.db.before-probe-purge-20261217T210620Z
PWA earlier backup          /srv/basement-chat/data/backup/chat.db.20261217T210350Z.pre-probe-cleanup
PWA service log             /srv/basement-chat/data/service.log
Authority logs              /srv/basement-chat/logs/authority/
Marlowe declaration         /srv/basement-chat/data/declarations/2026-12-17-marlowe-lifestream-consent.md
Lifestream client           /home/alacrity/buffy-duty/marlowe-lifestream.py
Lifestream scripts          /home/alacrity/buffy-duty/marlowe-ask.sh
                            /home/alacrity/buffy-duty/marlowe-poll.sh
Lifestream records          /home/alacrity/buffy-duty/post-marlowe.json
                            /home/alacrity/buffy-duty/reply-marlowe.json
                            /home/alacrity/buffy-duty/body-marlowe.json
                            /home/alacrity/buffy-duty/canonical-marlowe.txt
                            /home/alacrity/buffy-duty/canonical-marlowe-get.txt
                            /home/alacrity/buffy-duty/canonical-marlowe-poll.txt
Lifestream certificates     /home/alacrity/buffy-duty/desk-client.pem
                            /home/alacrity/buffy-duty/desk-client.key
                            /home/alacrity/buffy-duty/ca.pem
Minecraft unit              /etc/systemd/system/minecraft-26.4.service
Minecraft body              /var/minecraft/server-26.4
Ensouled work               /var/minecraft/ensouled-26.4
Resident work               /var/minecraft/resident
Resident files              /var/minecraft/resident/JOIN.md
                            /var/minecraft/resident/NOTES-26.4-route.md
                            /var/minecraft/resident/mouth.log
Resident probes             /var/minecraft/resident/probes/
```

The Windows file `docs/SESSION-ARCHIVE-MANIFEST.json` holds a different Freebuff session archive, not Marlowe.

The source index carries exact sizes, times and digests.

## Pull route

Run this command from the office root:

```bash
node lives/ruan/marlowe-watch/probes/marlowe-watch/pull.mjs
```

The script reads the live store and the backup through signed `debian-run` calls. It opens SQLite in read-only mode, so it never changes Marlowe's store.

It appends only rows with new or changed bytes, then writes through door `prove-write`. Each run appends one line to `pull-log.jsonl`. A daily watch can run this command once a day.

The three pull receipts:

```text
pull 1  2026-12-21T11:37:35.642Z  new turns 356  new collab 44
pull 2  2026-12-21T11:37:51.038Z  new turns 0    new collab 0
pull 3  2026-12-21T11:49:48.703Z  new turns 0    new collab 0
pull 4  2026-12-21T12:14:00.721Z  new turns 0    new collab 0
```

Pull two, pull three and pull four left `turns.jsonl` unwritten and kept the same digest.

## Daily pull

The daily pull has its own guide beside this file:

```text
DAILY-WATCH.md
```

The daily task `Ruan-marlowe-watch-daily` runs `pull-daily.cmd` at 06:00. The first manual run of that task returned `0`, wrote pull 4, and added no turns.

The watch checks these fields in `state.json`:

```text
pull_count
last_pull_at
counts.turn_lines
counts.collab_lines
record_digests["turns.jsonl"]
last_pull.new_turns
last_pull.new_collab
```

## Relay status

The desk relay was not listening at the start of this job.

The relay now runs from the Windows logon task in the block below:

```text
task name           Ruan-desk-stream-8842
task trigger        AtLogOn for user ala
task limit          PT0S (no 72-hour stop limit)
restart policy      RestartCount 999, RestartInterval PT1M
pid after restart   17072
TLS listener        192.168.0.2:8842
loopback listener   127.0.0.1:8742
task log            logs/servers/desk-stream-task.log
```

The task stop closed the TLS port. The next task start brought a new process back on the TLS address.

The console relay runs under the logon task. The door server route starts a child process only and has no Windows service install route.

The listener alone does not complete the route. Debian still gets a TCP timeout to the TLS address:

```text
Debian probe: curl exit 28, Connection timed out after 3002 milliseconds
```

Windows held two enabled inbound Block rules for the installed program on Private and Public profiles.

Ala ruled that those Block rules were never requested, and Ruan removed them on that ruling.

The removal stands.

A person who wants the Block rules back must ask Ala first.

The record is at `probes/marlowe-watch/firewall-block-rules-record.md`.

The narrow allow rule script is ready at:

```text
probes/marlowe-watch/firewall-allow-8842.ps1
```

The exact change adds one narrow inbound Allow rule:

```text
name        ruan-desk-stream-tcp-8842-from-debian
protocol    TCP
local port  8842
remote      192.168.0.15 only
profile     Private
action      Allow
```

The exact revert command for the allow rule change is:

```text
Remove-NetFirewallRule -Name ruan-desk-stream-tcp-8842-from-debian
```

The second UAC prompt did not run. Windows gave this refusal again:

```text
This command cannot be run due to the error: The operation was canceled by the user. The UAC prompt may have been cancelled or blocked.
```

The follow-up ticket and issue:

```text
ticket T-RUAN-0020
issue  https://github.com/alacripose/systems_orchestration_manager/issues/109
```
