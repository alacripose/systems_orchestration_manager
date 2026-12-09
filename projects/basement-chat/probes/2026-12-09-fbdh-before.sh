#!/bin/sh
# Capture the exact model request on the isolated 8446 instance, using a backup of the live store so the
# assistant/tool rows that carry the stop line are in the 24-row window. The served 8443 unit is not touched.
set -u
B=https://127.0.0.1:8446
DATA=/srv/basement-chat/probes/data-8446
OUT=/srv/basement-chat/probes/before-request.json
BIN=/srv/basement-chat/basement-chat-posix
pid=$(pgrep -f "port 8446" | head -1 || true)
[ -n "$pid" ] && kill "$pid" && sleep 1
rm -f "$DATA/chat.db" "$DATA/chat.db-wal" "$DATA/chat.db-shm" "$DATA/last-request.json"
/usr/bin/sqlite3 -cmd ".timeout 3000" /srv/basement-chat/data/chat.db ".backup '$DATA/chat.db'"
BASEMENT_CHAT_DUMP=1 setsid nohup "$BIN" --host 127.0.0.1 --port 8446 --web /srv/basement-chat/web \
  --data "$DATA" --secret /srv/basement-chat/secret \
  --contract /srv/basement-chat/contract/civilian-contract.md --origin https://127.0.0.1:8446 \
  > /srv/basement-chat/probes/8446-fbdh.log 2>&1 < /dev/null &
sleep 3
ID="t-before-$(date +%s)"
curl -sk -X POST "$B/api/chat" -H 'Content-Type: application/json' \
  -d "{\"text\":\"Reply with the single word: before.\",\"turn\":\"$ID\"}"
echo
sleep 8
cp "$DATA/last-request.json" "$OUT"
echo "turn=$ID"
echo "request_bytes=$(wc -c < "$OUT")"
echo "stop_line_hits=$(grep -c 'stopped the previous response' "$OUT" || true)"
echo "do_not_continue_hits=$(grep -c 'do not continue' "$OUT" || true)"
echo "roles=$(grep -o '\\"role\\":\\"[a-z]*\\"' "$OUT" | sort | uniq -c | tr '\n' ' ')"
