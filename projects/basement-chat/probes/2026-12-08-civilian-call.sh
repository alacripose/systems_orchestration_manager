#!/bin/sh
# One real turn with one tool call, to read the stored civilian name and feeling for that call.
ID="t-civ-$(date +%s)"
curl -sk -X POST https://127.0.0.1:8443/api/chat -H 'Content-Type: application/json' \
  -d "{\"text\":\"Use the sh tool once to run hostname. Say one sentence before the call and one sentence after it.\",\"turn\":\"$ID\"}" \
  > /srv/basement-chat/probes/ap-fb-bc-003/civilian-turn.json
echo "turn=$ID"
