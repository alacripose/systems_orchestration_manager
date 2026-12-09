#!/bin/sh
# Restart the served unit onto the installed build, then post one three-call turn.
systemctl restart popit-basement-chat
sleep 2
systemctl is-active popit-basement-chat
/srv/basement-chat/probes/2026-12-09-turn-on.sh 8443 "Use the sh tool for three calls, one per message: 1) hostname 2) date -u 3) pwd. Begin the sentence before each call with one state in square brackets, and use a different state for each call. Say one sentence after each result."
