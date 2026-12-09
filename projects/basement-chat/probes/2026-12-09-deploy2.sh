#!/bin/sh
# Build, install, correct the old rows, restart when idle, then post the two-call turn.
cd /srv/basement-chat || exit 1
./build.sh > probes/build.log 2>&1
grep -c ' error' probes/build.log
install -m755 bb.new basement-chat-posix
/usr/bin/sqlite3 data/chat.db < probes/correct-name-and-feelings.sql
n=$(/usr/bin/sqlite3 data/chat.db "select count(*) from turns where state='running';")
echo "running=$n"
if [ "$n" = "0" ]; then
    systemctl restart popit-basement-chat
    sleep 3
fi
systemctl is-active popit-basement-chat
probes/2026-12-09-post2.sh
