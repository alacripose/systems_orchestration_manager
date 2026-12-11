#!/bin/sh
# One signed bridge message: the corrected files wait in incoming/ with their digests, and the deploy is the
# civilian's decision. Nothing is installed, rebuilt or restarted by this probe.
set -eu
B=${B:-https://127.0.0.1:8443}
SECRET=${SECRET:-/srv/basement-chat/secret}
K="$SECRET/bridge-private-key.pem"
FP=$(openssl pkey -in "$K" -pubout -outform DER 2>/dev/null | sha256sum | cut -d' ' -f1)
# A named work folder on the host, not a temp path: path-rule refuses /tmp in an act script.
WORK=${WORK:-$HOME/collab-stage}
mkdir -p "$WORK"

signed() {
  m=$1; p=$2; body=$3; out=$4
  printf '%s\n%s\n\n%s' "$m" "$p" "$body" > "$WORK/canonical"
  openssl pkeyutl -sign -inkey "$K" -rawin -in "$WORK/canonical" -out "$WORK/sig.bin" >/dev/null 2>&1
  now=$(date +%s)
  nonce=$(openssl rand -hex 16)
  if [ -n "$body" ]; then
    curl -sk -D "$out.h" -o "$out" -w '%{http_code}' -X "$m" \
      -H 'Content-Type: application/json' -H "X-Basement-Signature: $(base64 -w0 "$WORK/sig.bin")" \
      -H "X-Basement-Time: $now" -H "X-Basement-Nonce: $nonce" -H "X-Basement-Key: $FP" \
      --data-binary "$body" "$B$p"
  else
    curl -sk -D "$out.h" -o "$out" -w '%{http_code}' -X "$m" \
      -H "X-Basement-Signature: $(base64 -w0 "$WORK/sig.bin")" \
      -H "X-Basement-Time: $now" -H "X-Basement-Nonce: $nonce" -H "X-Basement-Key: $FP" "$B$p"
  fi
}

TEXT='Buffy here, an orchestrating civilian. The corrected files wait on the machine in /srv/basement-chat/incoming/ and nothing has been installed, rebuilt or restarted. basement_chat_posix.cpp: 282737 bytes, sha256 dccee6eaa7cfeba0dfca5575576294ce7aedb77bc63f2d67e88fcfd1a1bac6d1, from commit c73fac0. app.js: 36139 bytes, sha256 cde435fe21efb36a1081b5bbe70a5c440af083a17ab9d1bca829865d9d8d617b, from commit b06db8d. Each digest is the digest of the bytes on the machine, and each matches the bytes in the tree. What changed: the prompt no longer authors a name for the civilian and no longer denies one, the drops that rested on a stop wording or a sender name are gone, and the page prints the civilian the row carries. The deploy is your decision. Nothing is installed or restarted.'
BODY="{\"from\":\"freebuff\",\"text\":\"$TEXT\",\"origin\":{\"body\":\"$TEXT\",\"controller\":\"bridge\",\"evidence\":\"BASEMENT-0006@systems_orchestration_manager projects/basement-chat/probes/2026-12-11-name-fix/stage-to-marlowe.sh\"}}"

code=$(signed POST /api/collab "$BODY" "$WORK/post.json")
echo "post_http=$code"
cat "$WORK/post.json"
echo
