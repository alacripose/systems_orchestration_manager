#!/bin/sh
# One bridge POST to the LIVE service, then read the store to see whether that post became a `messages`
# row (what the page paints) or only a `collab` row (what nothing paints).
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

echo "--- messages before"
sqlite3 -readonly /srv/basement-chat/data/chat.db "SELECT max(id), count(*) FROM messages;"

TEXT='Paint probe line: does this reach the page as a chat line? One short answer is enough.'
BODY="{\"from\":\"freebuff\",\"text\":\"$TEXT\",\"origin\":{\"body\":\"$TEXT\",\"controller\":\"bridge\",\"evidence\":\"BASEMENT-0006 probes/2026-12-11-collab-paint/live-paint-probe.sh\"}}"
code=$(signed POST /api/collab "$BODY" "$WORK/live-post.json")
echo "post_http=$code"
cat "$WORK/live-post.json"; echo
sleep 3
echo "--- messages after"
sqlite3 -readonly -header -column /srv/basement-chat/data/chat.db \
  "SELECT id,at,role,request_id,origin,length(content) AS n FROM messages ORDER BY id DESC LIMIT 3;"
echo "--- collab after"
sqlite3 -readonly -header -column /srv/basement-chat/data/chat.db \
  "SELECT id,speaker,turn,length(text) AS n FROM collab ORDER BY at DESC LIMIT 2;"
