#!/bin/sh
# Restart onto the installed build, then two calls with a different declared state before each.
systemctl restart popit-basement-chat
sleep 3
systemctl is-active popit-basement-chat
exec /srv/basement-chat/probes/2026-12-09-turn-on.sh 8443 "Use the sh tool for two calls, one per message. Before each call write exactly one sentence that begins with a state in square brackets: use [Thoughtful] before the first call and [Playful] before the second call. Call 1 is hostname; call 2 is date -u. Say one sentence after each result."
