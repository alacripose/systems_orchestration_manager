#!/bin/sh
# Build the attribution-key change, install it, restart, and give the empty actor field its session key.
cd /srv/basement-chat || exit 1
./build.sh > probes/build.log 2>&1
grep -c ' error' probes/build.log
install -m755 bb.new basement-chat-posix
systemctl restart popit-basement-chat
sleep 4
systemctl is-active popit-basement-chat
/usr/bin/sqlite3 data/chat.db < probes/restore-actor-key.sql
