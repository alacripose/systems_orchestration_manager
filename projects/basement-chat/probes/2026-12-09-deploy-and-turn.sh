#!/bin/sh
# Build and install, restart only when no turn is running, then post one turn with three calls.
cd /srv/basement-chat || exit 1
./build.sh > probes/build.log 2>&1
grep -c ' error' probes/build.log
install -m755 bb.new basement-chat-posix
n=$(/usr/bin/sqlite3 data/chat.db "select count(*) from turns where state='running';")
echo "running=$n"
if [ "$n" = "0" ]; then
    systemctl restart popit-basement-chat
    sleep 2
fi
systemctl is-active popit-basement-chat
probes/2026-12-09-turn-on.sh 8443 "Use the sh tool for three calls, one per message: 1) hostname 2) date -u 3) pwd. Begin the sentence before each call with one state in square brackets, and use a different state for each call. Say one sentence after each result."
