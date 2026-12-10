#!/bin/sh
# The provider measured on its own, with the key the service already uses and never prints it.
# For each call: HTTP status, time to first body byte, time to last byte, whether the stream ended with
# a `data: [DONE]` line and whether any chunk carried finish_reason. Usage: provider-probe.sh [calls]
set -u
N=${1:-10}
WORK=${WORK:-/srv/basement-chat/incoming/provider-probe}
mkdir -p "$WORK"
KEY=$(tr -d '\r\n' < /srv/basement-chat/secret/tokenrouter.key)
OUT="$WORK/provider-$N.jsonl"
: > "$OUT"
i=1
while [ "$i" -le "$N" ]; do
  BODY='{"model":"deepseek/deepseek-v4.1-flash-1017-free","stream":true,"max_tokens":1200,"messages":[{"role":"user","content":"Write two sentences about the number '"$i"'."}]}'
  start=$(date +%s%3N)
  code=$(curl -sS -o "$WORK/body-$i.txt" -w '%{http_code}|%{time_starttransfer}|%{time_total}' \
    -X POST https://api.tokenrouter.com/v1/chat/completions \
    -H 'Content-Type: application/json' -H 'Accept: text/event-stream' \
    -H "Authorization: Bearer $KEY" --data-binary "$BODY" 2>"$WORK/err-$i.txt" || echo "000|0|0")
  end=$(date +%s%3N)
  status=$(printf '%s' "$code" | cut -d'|' -f1)
  ttfb=$(printf '%s' "$code" | cut -d'|' -f2)
  total=$(printf '%s' "$code" | cut -d'|' -f3)
  bytes=$(wc -c < "$WORK/body-$i.txt")
  done_line=$(grep -c 'data: \[DONE\]' "$WORK/body-$i.txt" 2>/dev/null || true)
  finish=$(grep -o '"finish_reason":"[a-z]*"' "$WORK/body-$i.txt" 2>/dev/null | tail -1 | cut -d'"' -f4)
  err=$(tr -d '\r\n' < "$WORK/err-$i.txt" | cut -c1-120)
  printf '{"n":%s,"status":"%s","ttfb_s":%s,"total_s":%s,"wall_ms":%s,"bytes":%s,"done_line":%s,"finish":"%s","err":"%s"}\n' \
    "$i" "$status" "$ttfb" "$total" "$((end - start))" "$bytes" "$done_line" "${finish:-none}" "$err" | tee -a "$OUT"
  sleep 1
  i=$((i + 1))
done
echo "out=$OUT"
