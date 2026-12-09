#!/bin/sh
# Build, install, correct rows that carry the old fixed name, restart, then three calls that must yield three
# different names from the wheel.
cd /srv/basement-chat || exit 1
./build.sh > probes/build.log 2>&1
grep -c ' error' probes/build.log
install -m755 bb.new basement-chat-posix
/usr/bin/sqlite3 data/chat.db < probes/correct-percall-name.sql
systemctl restart popit-basement-chat
sleep 4
systemctl is-active popit-basement-chat
probes/2026-12-09-turn-on.sh 8443 "Use the sh tool for three calls, one per message. Before the first call write a sentence that begins with [Thoughtful]. Before the second call write a sentence that begins with [Playful]. Before the third call write a sentence that begins with [Anxious]. The calls are: 1) hostname 2) date -u 3) pwd. Say one sentence after each result."
