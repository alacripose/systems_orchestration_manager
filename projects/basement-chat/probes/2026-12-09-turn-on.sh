#!/bin/sh
# Post one turn to an instance and print its id. Usage: turn-on.sh <port> <text>
PORT=$1
shift
ID="t-$(date +%s)-$PORT"
printf '{"text":"%s","turn":"%s"}' "$*" "$ID" > /srv/basement-chat/probes/turn-body.json
curl -sk -X POST "https://127.0.0.1:$PORT/api/chat" -H 'Content-Type: application/json' \
    --data @/srv/basement-chat/probes/turn-body.json > /srv/basement-chat/probes/turn-$PORT.json
printf 'turn=%s\n' "$ID"
head -c 160 /srv/basement-chat/probes/turn-$PORT.json
echo
