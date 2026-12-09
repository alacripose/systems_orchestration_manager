#!/bin/sh
# After capture: the same request path with the origin filter. The 8446 data still holds the copied live store,
# so rows 737 and 738 are the same rows the before capture carried.
set -u
B=https://127.0.0.1:8446
DATA=/srv/basement-chat/probes/data-8446
OUT=/srv/basement-chat/probes/after-request.json
BIN=/srv/basement-chat/basement-chat-posix
pid=$(pgrep -f "port 8446" | head -1 || true)
[ -n "$pid" ] && kill "$pid" && sleep 1
cp -f /srv/basement-chat/bb.new "$BIN"
rm -f "$DATA/last-request.json"
BASEMENT_CHAT_DUMP=1 setsid nohup "$BIN" --host 127.0.0.1 --port 8446 --web /srv/basement-chat/web \
  --data "$DATA" --secret /srv/basement-chat/secret \
  --contract /srv/basement-chat/contract/civilian-contract.md --origin https://127.0.0.1:8446 \
  > /srv/basement-chat/probes/8446-fbdh-after.log 2>&1 < /dev/null &
sleep 3
ID="t-after-$(date +%s)"
curl -sk -X POST "$B/api/chat" -H 'Content-Type: application/json' \
  -d "{\"text\":\"Do not continue the essay. Reply with the single word: owner.\",\"turn\":\"$ID\"}"
echo
sleep 8
cp "$DATA/last-request.json" "$OUT"
echo "turn=$ID"
echo "request_bytes=$(wc -c < "$OUT")"
echo "stop_line_hits=$(grep -c 'stopped the previous response' "$OUT" || true)"
echo "honeypot_hits=$(grep -c 'Honeypot behavior' "$OUT" || true)"
echo "previous_response_hits=$(grep -c 'previous response' "$OUT" || true)"
echo "owner_prompt_hits=$(grep -c 'Do not continue the essay' "$OUT" || true)"
echo "row737_marker_hits=$(grep -c 'steer subsystem already exists' "$OUT" || true)"
echo "== origins =="
/usr/bin/sqlite3 -cmd ".timeout 3000" -list "$DATA/chat.db" \
  "select id, role, origin from messages where id in (737,738); select origin, count(*) from messages group by origin;"
