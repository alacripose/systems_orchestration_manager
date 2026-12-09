#!/bin/sh
# AT-26 restart leg: start a three-call turn in Chromium, restart the harness while the first call is running,
# and let the page follow the turn across the restart. Boot re-runs an unfinished turn (turn_resume_all).
cd /srv/basement-chat
i=0
while [ "$i" -lt 60 ]; do
    n=$(/usr/bin/sqlite3 /srv/basement-chat/data/chat.db "select count(*) from turns where state='running';")
    [ "$n" = "0" ] && break
    i=$((i + 1))
    sleep 5
done
probes/2026-12-08-ap-fb-bc-003-browser-chromium.sh probes/prompt-restart.txt probes/ap-fb-bc-003/restart.json full > probes/restart.log 2>&1 &
RUN=$!
sleep 14
systemctl restart popit-basement-chat
echo "restart issued at $(date -u +%Y-%m-%dT%H:%M:%SZ)" >> probes/restart-actions.log
wait "$RUN"
echo "probe exit $?" >> probes/restart-actions.log
