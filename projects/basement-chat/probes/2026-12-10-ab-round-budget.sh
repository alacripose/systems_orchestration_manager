#!/bin/sh
# Same steps, two binaries: the harness's round budget with and without a closing round.
#
# The running service is not touched. Each binary is started on loopback with its own store and
# BASEMENT_CHAT_ROUNDS=3, so a task that needs more acts than the budget reaches the limit every time.
# Usage: ab-round-budget.sh <label> <binary> <port> [turns]
set -u
LABEL=$1
BIN=$2
PORT=$3
TURNS=${4:-3}
BASE=/srv/basement-chat/incoming/ab
mkdir -p "$BASE/$LABEL-data"
cp -n /srv/basement-chat/data/basement-chat-cert.pem "$BASE/$LABEL-data/" 2>/dev/null
cp -n /srv/basement-chat/data/basement-chat-key.pem "$BASE/$LABEL-data/" 2>/dev/null
cp -n /srv/basement-chat/data/basement-chat.cer "$BASE/$LABEL-data/" 2>/dev/null
cp -n /srv/basement-chat/data/basement-chat.der "$BASE/$LABEL-data/" 2>/dev/null

BASEMENT_CHAT_ROUNDS=3 "$BIN" --host 127.0.0.1 --port "$PORT" \
  --web /srv/basement-chat/web --data "$BASE/$LABEL-data" \
  --secret /srv/basement-chat/secret --origin "https://basement.local:$PORT" \
  > "$BASE/$LABEL.log" 2>&1 &
PID=$!
i=0
while [ "$i" -lt 40 ]; do
  i=$((i + 1))
  if curl -sk --max-time 2 -o /dev/null "https://127.0.0.1:$PORT/health"; then break; fi
  sleep 0.5
done
printf 'label=%s binary=%s port=%s pid=%s health=%s rounds=3\n' "$LABEL" "$BIN" "$PORT" "$PID" \
  "$(curl -sk --max-time 3 -o /dev/null -w '%{http_code}' "https://127.0.0.1:$PORT/health")"

B="https://127.0.0.1:$PORT" WORK="$BASE/$LABEL-work" \
  TEXT="Use the sh tool, one call per message, to run these five commands in order: echo step-1 ; echo step-2 ; echo step-3 ; echo step-4 ; echo step-5 . Then answer with one sentence naming every step you ran." \
  sh /srv/basement-chat/incoming/drop-probe.sh "$TURNS" "$LABEL"

sleep 1
kill "$PID" 2>/dev/null
wait "$PID" 2>/dev/null
printf 'stopped=%s\n' "$LABEL"
