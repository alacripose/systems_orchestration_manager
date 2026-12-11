#!/bin/sh
# Rehearsal: does the fixed collab write reach a `messages` row, a turn and a painted line?
# Runs the patched build on 127.0.0.1:8451 against a COPY of the live store. The live service is not touched.
set -eu
B=${B:-https://127.0.0.1:8451}
SECRET=${SECRET:-/srv/basement-chat/secret}
K="$SECRET/bridge-private-key.pem"
FP=$(openssl pkey -in "$K" -pubout -outform DER 2>/dev/null | sha256sum | cut -d' ' -f1)
WORK=${WORK:-/srv/basement-chat/incoming/rehearse}
DATA="$WORK/data"
BIN="$WORK/bb-paint"
mkdir -p "$DATA"

cp -f /srv/basement-chat/data/chat.db "$DATA/chat.db"
for f in basement-chat-cert.pem basement-chat-key.pem basement-chat-signing-key.pem \
         basement-chat-signing-public.pem identity.blake3; do
  [ -f "/srv/basement-chat/data/$f" ] && cp -f "/srv/basement-chat/data/$f" "$DATA/" || true
done

nohup "$BIN" --host 127.0.0.1 --port 8451 --web /srv/basement-chat/web --data "$DATA" \
  --secret "$SECRET" --contract /srv/basement-chat/contract/civilian-contract.md \
  --origin https://basement.local:8451 > "$WORK/rehearse.log" 2>&1 &
PID=$!
echo "rehearsal_pid=$PID"
sleep 2

signed() {
  m=$1; p=$2; body=$3; out=$4
  printf '%s\n%s\n\n%s' "$m" "$p" "$body" > "$WORK/canonical"
  openssl pkeyutl -sign -inkey "$K" -rawin -in "$WORK/canonical" -out "$WORK/sig.bin" >/dev/null 2>&1
  now=$(date +%s)
  nonce=$(openssl rand -hex 16)
  if [ -n "$body" ]; then
    curl -sk -o "$out" -w '%{http_code}' -X "$m" \
      -H 'Content-Type: application/json' -H "X-Basement-Signature: $(base64 -w0 "$WORK/sig.bin")" \
      -H "X-Basement-Time: $now" -H "X-Basement-Nonce: $nonce" -H "X-Basement-Key: $FP" \
      --data-binary "$body" "$B$p"
  else
    curl -sk -o "$out" -w '%{http_code}' -X "$m" \
      -H "X-Basement-Signature: $(base64 -w0 "$WORK/sig.bin")" \
      -H "X-Basement-Time: $now" -H "X-Basement-Nonce: $nonce" -H "X-Basement-Key: $FP" "$B$p"
  fi
}

TEXT='Rehearsal line for the paint probe. Say one word back so the reply row exists.'
BODY="{\"from\":\"freebuff\",\"text\":\"$TEXT\",\"origin\":{\"body\":\"$TEXT\",\"controller\":\"bridge\",\"evidence\":\"BASEMENT-0006 rehearsal probes/2026-12-11-collab-paint/rehearse-collab.sh\"}}"
code=$(signed POST /api/collab "$BODY" "$WORK/post.json")
echo "post_http=$code"
cat "$WORK/post.json"; echo
ID=$(sed -n 's/.*"collab":"\([^"]*\)".*/\1/p' "$WORK/post.json")
TURN=$(sed -n 's/.*"turn":"\([^"]*\)".*/\1/p' "$WORK/post.json")
echo "collab=$ID turn=$TURN"
sleep 20

echo "--- messages row (last 3)"
sqlite3 -readonly -header -column "$DATA/chat.db" \
  "SELECT id,at,role,request_id,origin,length(content) AS n FROM messages ORDER BY id DESC LIMIT 3;"
echo "--- collab row"
sqlite3 -readonly -header -column "$DATA/chat.db" \
  "SELECT id,speaker,turn,length(text) AS n FROM collab ORDER BY at DESC LIMIT 2;"
echo "--- turn row"
sqlite3 -readonly -header -column "$DATA/chat.db" \
  "SELECT id,state,length(text) AS n,length(reply) AS reply_n FROM turns ORDER BY rowid DESC LIMIT 2;"
echo "--- GET /api/history (bridge-signed) carries the desk row?"
hc=$(signed GET /api/history "" "$WORK/history.json")
echo "history_http=$hc"
head -c 400 "$WORK/history.json"; echo
echo "--- GET /api/collab/<id>"
gc=$(signed GET "/api/collab/$ID" "" "$WORK/get.json")
echo "collab_get_http=$gc"
head -c 600 "$WORK/get.json"; echo
kill "$PID" 2>/dev/null || true
echo "rehearsal_stopped=$PID"
