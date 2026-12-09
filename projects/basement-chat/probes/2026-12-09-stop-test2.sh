#!/bin/sh
# A real stop: kill the 8446 server during model generation, four times. Recovery sees attempts 3 on the last
# start and closes the turn as failed/turn-interrupted. The store is a fresh copy of the live store.
set -u
B=https://127.0.0.1:8446
DB=/srv/basement-chat/probes/data-8446/chat.db
DATA=/srv/basement-chat/probes/data-8446
BIN=/srv/basement-chat/basement-chat-posix
LOG=/srv/basement-chat/probes/8446-stop2.log
OUT=/srv/basement-chat/probes/stop-test2.json
start() {
  setsid nohup "$BIN" --host 127.0.0.1 --port 8446 --web /srv/basement-chat/web \
    --data "$DATA" --secret /srv/basement-chat/secret \
    --contract /srv/basement-chat/contract/civilian-contract.md --origin https://127.0.0.1:8446 \
    >> "$LOG" 2>&1 < /dev/null &
  for i in $(seq 1 120); do
    sleep 0.5
    curl -sk --max-time 2 "$B/api/health" >/dev/null 2>&1 && return 0
  done
  return 1
}
stop8446() {
  pkill -9 -f "basement-chat-posix.*8446" 2>/dev/null || true
  for i in $(seq 1 40); do ss -ltn 2>/dev/null | grep -q ':8446 ' || return 0; sleep 0.5; done
  return 1
}
stop8446
rm -f "$DB" "$DB-wal" "$DB-shm" "$OUT"
/usr/bin/sqlite3 -cmd ".timeout 3000" /srv/basement-chat/data/chat.db ".backup '$DB'"
start || { echo "start-failed" > "$OUT"; exit 1; }
ID="t-stop2-$(date +%s)"
echo "turn=$ID" > "$OUT"
curl -sk -X POST "$B/api/chat" -H 'Content-Type: application/json' \
  -d "{\"text\":\"Write a 700-word essay about the sea. Do not use a tool.\",\"turn\":\"$ID\"}" >> "$OUT"
echo >> "$OUT"
for cycle in 1 2 3 4; do
  sleep 1
  stop8446
  start || { echo "restart-failed cycle=$cycle" >> "$OUT"; break; }
  echo "cycle=$cycle restarted" >> "$OUT"
done
sleep 3
echo "== turn ==" >> "$OUT"
curl -sk "$B/api/turn/$ID" >> "$OUT"
echo >> "$OUT"
echo "== store ==" >> "$OUT"
/usr/bin/sqlite3 -line -cmd ".timeout 3000" "$DB" \
  "select id,state,code,attempts,substr(error,1,180) from turns where id='$ID'; select role, count(*) from messages where content like '%stopped the previous response%' or content like '%do not continue%' group by role; select count(*) as user_rows_with_stop from messages where role='user' and (content like '%stopped the previous response%' or content like '%do not continue%');" >> "$OUT"
cat "$OUT"
