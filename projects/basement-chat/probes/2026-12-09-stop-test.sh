#!/bin/sh
# Real stop test on the isolated 8446 instance: one turn is killed during its tool call three times. The third
# restart must close it as failed with code turn-interrupted, with no user row carrying the client stop line.
set -u
B=https://127.0.0.1:8446
DB=/srv/basement-chat/probes/data-8446/chat.db
BIN=/srv/basement-chat/basement-chat-posix
LOG=/srv/basement-chat/probes/8446-stop.log
OUT=/srv/basement-chat/probes/stop-test.json
ID="t-stop-$(date +%s)"
start() {
  setsid nohup "$BIN" --host 127.0.0.1 --port 8446 --web /srv/basement-chat/web \
    --data /srv/basement-chat/probes/data-8446 --secret /srv/basement-chat/secret \
    --contract /srv/basement-chat/contract/civilian-contract.md --origin https://127.0.0.1:8446 \
    >> "$LOG" 2>&1 < /dev/null &
  for i in $(seq 1 120); do
    sleep 0.5
    if curl -sk --max-time 2 "$B/health" >/dev/null 2>&1; then return 0; fi
  done
  return 1
}
state_of() { curl -sk --max-time 5 "$B/api/turn/$ID"; }
echo "turn=$ID" > "$OUT"
# A clean copy of the live store, so the stop test does not inherit an orphaned turn from an earlier probe.
pkill -9 -f "basement-chat-posix.*8446" 2>/dev/null || true
for i in $(seq 1 40); do ss -ltn 2>/dev/null | grep -q ':8446 ' || break; sleep 0.5; done
rm -f "$DB" "$DB-wal" "$DB-shm"
/usr/bin/sqlite3 -cmd ".timeout 3000" /srv/basement-chat/data/chat.db ".backup '$DB'"
start || { echo "start-failed" >> "$OUT"; cat "$OUT"; exit 1; }
curl -sk -X POST "$B/api/chat" -H 'Content-Type: application/json' \
  -d "{\"text\":\"Use the sh tool once. Run this exact command: sleep 60. Write one short sentence before it that begins with [Thoughtful].\",\"turn\":\"$ID\"}" >> "$OUT"
echo >> "$OUT"
for cycle in 1 2 3; do
  phase=""
  for i in $(seq 1 90); do
    sleep 1
    row=$(state_of || true)
    phase=$(printf '%s' "$row" | sed -n 's/.*"phase":"\([^"]*\)".*/\1/p')
    [ "$phase" = "tool" ] && break
    printf '%s' "$row" | grep -q '"state":"running"' || break
  done
  echo "cycle=$cycle phase=$phase" >> "$OUT"
  pkill -9 -f "basement-chat-posix.*8446" 2>/dev/null || true
  for i in $(seq 1 40); do ss -ltn 2>/dev/null | grep -q ':8446 ' || break; sleep 0.5; done
  start || { echo "restart-failed cycle=$cycle" >> "$OUT"; break; }
  sleep 2
done
sleep 3
echo "== turn ==" >> "$OUT"
curl -sk "$B/api/turn/$ID" >> "$OUT"
echo >> "$OUT"
echo "== history user rows ==" >> "$OUT"
curl -sk "$B/api/history" | tr ',' '\n' | grep -c 'stopped the previous' >> "$OUT" || true
echo "== store ==" >> "$OUT"
/usr/bin/sqlite3 -line "$DB" "select id,state,code,attempts,error from turns where id='$ID'; select role, count(*) from messages where content like '%The user stopped the previous response%' or content like '%do not continue, finish or redo%' group by role; select count(*) as user_rows_with_stop from messages where role='user' and (content like '%The user stopped the previous response%' or content like '%do not continue, finish or redo%');" >> "$OUT"
cat "$OUT"
