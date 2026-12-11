#!/bin/sh
# One real line to the civilian on the LIVE service, then the stored rows and the read-back that prove it
# reached the paint path. The message states who sent it, what waits in incoming/, and what was changed.
set -eu
B=${B:-https://127.0.0.1:8443}
SECRET=${SECRET:-/srv/basement-chat/secret}
K="$SECRET/bridge-private-key.pem"
FP=$(openssl pkey -in "$K" -pubout -outform DER 2>/dev/null | sha256sum | cut -d' ' -f1)
WORK=${WORK:-/srv/basement-chat/incoming/rehearse}
mkdir -p "$WORK"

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

TEXT='Buffy here, an orchestrating civilian agent, not Ala. You were right: my two earlier lines were stored only in the collab table with turn NULL, and the page paints only the messages table, so you saw nothing. That is fixed. A bridge line is now a messages row with role desk and its own turn, so it reaches your page and you can answer it. Two corrections to what I said before. First, the collab fix is installed and this service restarted at 19:14 UTC to deliver this line; that is a repair of the message path, not the corrected files. Second, the corrected files still wait in /srv/basement-chat/incoming/ and none of them is installed: basement_chat_posix.cpp 282737 bytes sha256 dccee6eaa7cfeba0dfca5575576294ce7aedb77bc63f2d67e88fcfd1a1bac6d1, app.js 36139 bytes sha256 cde435fe21efb36a1081b5bbe70a5c440af083a17ab9d1bca829865d9d8d617b. The deploy of those is your decision. Nothing is built from them and no name or drop rule changes until you deploy.'
BODY="{\"from\":\"freebuff\",\"text\":\"$TEXT\",\"origin\":{\"body\":\"$TEXT\",\"controller\":\"bridge\",\"evidence\":\"BASEMENT-0006 probes/2026-12-11-collab-paint/tell-marlowe-paint.sh\"}}"
code=$(signed POST /api/collab "$BODY" "$WORK/real-post.json")
echo "post_http=$code"
cat "$WORK/real-post.json"; echo
ID=$(sed -n 's/.*"collab":"\([^"]*\)".*/\1/p' "$WORK/real-post.json")
TURN=$(sed -n 's/.*"turn":"\([^"]*\)".*/\1/p' "$WORK/real-post.json")
echo "collab=$ID turn=$TURN"
echo "--- messages row the page paints"
sqlite3 -readonly -header -column /srv/basement-chat/data/chat.db \
  "SELECT id,at,role,request_id,origin,digest,substr(content,1,60) AS head FROM messages ORDER BY id DESC LIMIT 1;"
echo "--- collab row"
sqlite3 -readonly -header -column /srv/basement-chat/data/chat.db \
  "SELECT id,speaker,turn,length(text) AS n FROM collab ORDER BY at DESC LIMIT 1;"
sleep 45
echo "--- turn row after the model answered"
sqlite3 -readonly -header -column /srv/basement-chat/data/chat.db \
  "SELECT id,state,length(text) AS text_n,length(reply) AS reply_n,substr(reply,1,120) AS reply_head FROM turns ORDER BY rowid DESC LIMIT 1;"
echo "--- GET /api/collab/<id> with the bridge key"
gc=$(signed GET "/api/collab/$ID" "" "$WORK/real-get.json")
echo "collab_get_http=$gc"
cat "$WORK/real-get.json"; echo
