#!/bin/sh
# Run the browser items in order, each only when the store has no running turn. A page that boots while a turn
# is running joins that turn and queues its own message, so a test started then measures the wrong turn.
cd /srv/basement-chat
wait_idle() {
    i=0
    while [ "$i" -lt 60 ]; do
        n=$(/usr/bin/sqlite3 /srv/basement-chat/data/chat.db "select count(*) from turns where state='running';")
        [ "$n" = "0" ] && return 0
        i=$((i + 1))
        sleep 5
    done
    return 1
}
wait_idle
probes/2026-12-08-ap-fb-bc-003-browser-chromium.sh probes/prompt-five.txt probes/ap-fb-bc-003/five.json five > probes/five.log 2>&1
wait_idle
probes/2026-12-08-ap-fb-bc-003-browser-chromium.sh probes/prompt-audio.txt probes/ap-fb-bc-003/audio.json audio > probes/audio.log 2>&1
