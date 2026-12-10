#!/bin/sh
# One real owner session, then N real turns, each followed to its stored row with a timestamped timeline.
#
# Runs on the Debian host (the service is there). The session is a real account: sign-up is open, and the
# account binds an Ed25519 key so every request carries the signature the service verifies. Nothing here
# reads a password, a key or a session from the owner's own account.
#
# Usage: 2026-12-10-drop-probe.sh [turns] [label]
# Output: one JSON line per turn on stdout, and the same in $WORK/timeline.jsonl
set -u
B=${B:-https://127.0.0.1:8443}
N=${1:-10}
LABEL=${2:-run}
WORK=${WORK:-/srv/basement-chat/incoming/drop-probe}
OUT=${OUT:-$WORK/timeline-$LABEL.jsonl}
mkdir -p "$WORK"
K="$WORK/owner-key.pem"
JAR="$WORK/owner.jar"
USER_NAME=$(tr -d '\r\n' < "$WORK/owner-name.txt" 2>/dev/null || true)
PASS='probe-pass-2026-12-10'
[ -n "$USER_NAME" ] || USER_NAME="probe-drop-$(date +%s)"

now_ms() { date +%s%3N; }
iso() { date -u +%Y-%m-%dT%H:%M:%S.%3NZ; }

if [ ! -s "$K" ]; then
  openssl genpkey -algorithm ED25519 -out "$K" 2>/dev/null
fi
openssl pkey -in "$K" -pubout -outform DER -out "$WORK/owner.der" 2>/dev/null
SPKI=$(base64 -w0 "$WORK/owner.der")
FP=$(sha256sum "$WORK/owner.der" | cut -d' ' -f1)

sign() { # canonical -> base64 signature on stdout
  printf '%s' "$1" > "$WORK/canonical.txt"
  openssl pkeyutl -sign -inkey "$K" -rawin -in "$WORK/canonical.txt" 2>/dev/null | base64 -w0
}

nonce() { openssl rand -hex 16; }

signed_post() { # path body outfile -> http code
  p=$1; body=$2; out=$3
  echo "$(sign "POST
$p

$body")" > "$WORK/sig.txt"
  curl -sk -b "$JAR" -c "$JAR" -o "$out" -w '%{http_code}' -X POST "$B$p" \
    -H 'Content-Type: application/json' \
    -H "X-Basement-Signature: $(cat "$WORK/sig.txt")" \
    -H "X-Basement-Time: $(date +%s)" \
    -H "X-Basement-Nonce: $(nonce)" \
    -H "X-Basement-Key: $FP" \
    --data-binary "$body"
}

signed_get() { # path outfile -> http code
  p=$1; out=$2
  echo "$(sign "GET
$p

")" > "$WORK/sig.txt"
  curl -sk -b "$JAR" -o "$out" -w '%{http_code}' "$B$p" \
    -H "X-Basement-Signature: $(cat "$WORK/sig.txt")" \
    -H "X-Basement-Time: $(date +%s)" \
    -H "X-Basement-Nonce: $(nonce)" \
    -H "X-Basement-Key: $FP"
}

field() { sed -n "s/.*\"$2\":\"\([^\"]*\)\".*/\1/p" "$1" | head -1; }

session() {
  body="{\"signing_key\":\"$SPKI\"}"
  code=$(signed_post /api/session/key "$body" "$WORK/key.json")
  echo "key_http=$code $(cat "$WORK/key.json")"
  code=$(curl -sk -b "$JAR" -c "$JAR" -o "$WORK/signup.html" -w '%{http_code}' -X POST "$B/sign-up" \
    --data-urlencode "username=$USER_NAME" --data-urlencode "password=$PASS" --data-urlencode "confirm=$PASS")
  echo "signup_http=$code account=$USER_NAME"
  if [ "$code" = "303" ]; then printf '%s\n' "$USER_NAME" > "$WORK/owner-name.txt"; fi
  code=$(signed_get /api/me "$WORK/me.json")
  echo "me_http=$code $(cat "$WORK/me.json")"
}

if [ ! -s "$JAR" ] || ! grep -q basement_session "$JAR" 2>/dev/null; then
  session
fi

: > "$OUT"
i=1
while [ "$i" -le "$N" ]; do
  TURN="t-probe-$LABEL-$i-$(date +%s)"
  TEXT=${TEXT:-"Use the sh tool once to run: echo drop-probe-$LABEL-$i. Then answer with one sentence saying which command you ran and what it printed."}
  BODY=$(printf '{"text":"%s","turn":"%s"}' "$TEXT" "$TURN")
  post_at=$(now_ms)
  code=$(signed_post /api/chat "$BODY" "$WORK/chat-$i.json")
  post_done=$(now_ms)
  accepted=$(cat "$WORK/chat-$i.json")
  # Follow the stored row, not the socket.
  state=""; first_text_ms=""; last_change_ms=$post_done; done_at=""
  j=0
  while [ "$j" -lt 240 ]; do
    j=$((j + 1))
    poll_at=$(now_ms)
    gc=$(signed_get "/api/turn/$TURN" "$WORK/turn-$i.json")
    row_state=$(field "$WORK/turn-$i.json" state)
    if [ "$row_state" != "$state" ]; then
      last_change_ms=$poll_at
      state=$row_state
    fi
    if [ -z "$first_text_ms" ] && [ -s "$WORK/turn-$i.json" ]; then
      if grep -q '"text":"[^"]' "$WORK/turn-$i.json" 2>/dev/null; then first_text_ms=$poll_at; fi
    fi
    if [ "$row_state" = "done" ] || [ "$row_state" = "failed" ] || [ -z "$row_state" ]; then
      done_at=$poll_at
      break
    fi
    sleep 1
  done
  row=$(cat "$WORK/turn-$i.json")
  rlen=$(printf '%s' "$row" | wc -c)
  printf '{"label":"%s","n":%s,"turn":"%s","post_http":%s,"post_at":"%s","accept_bytes":%s,"state":"%s","terminal_at":"%s","total_ms":%s,"first_text_at":"%s","stalled_ms":%s,"code":"%s","row_chars":%s}\n' \
    "$LABEL" "$i" "$TURN" "$code" "$(date -u -d @$((post_at / 1000)) +%Y-%m-%dT%H:%M:%SZ)" \
    "$(printf '%s' "$accepted" | wc -c)" "$state" \
    "$([ -n "$done_at" ] && date -u -d @$((done_at / 1000)) +%Y-%m-%dT%H:%M:%SZ || echo '')" \
    "$([ -n "$done_at" ] && echo $((done_at - post_at)) || echo -1)" \
    "$([ -n "$first_text_ms" ] && date -u -d @$((first_text_ms / 1000)) +%Y-%m-%dT%H:%M:%SZ || echo '')" \
    "$((last_change_ms - post_at))" "$(field "$WORK/turn-$i.json" code)" "$rlen" | tee -a "$OUT"
  i=$((i + 1))
done
echo "timeline=$OUT rows=$(wc -l < "$OUT")"
