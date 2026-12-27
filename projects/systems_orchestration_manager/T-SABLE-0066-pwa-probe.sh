#!/bin/sh
# T-SABLE-0066 bounded pwa probe for the Debian Basement Chat service.
# Asks /health and /api/history on loopback. Records HTTP status, seconds and timeout.
# Reads only. No secrets printed. Each request has a hard time limit.

BASE=https://127.0.0.1:8443
MAX_SECONDS=8
CONNECT_SECONDS=3

probe_one() {
  name="$1"
  path="$2"
  result=$(/usr/bin/curl -k -sS --connect-timeout "$CONNECT_SECONDS" --max-time "$MAX_SECONDS" -o /dev/null -w '%{http_code} %{time_total}' "$BASE$path" 2>/dev/null)
  rc=$?
  status=$(printf '%s' "$result" | cut -d' ' -f1)
  seconds=$(printf '%s' "$result" | cut -d' ' -f2)
  if [ -z "$status" ]; then status=000; fi
  if [ -z "$seconds" ]; then seconds=0.000; fi
  if [ "$rc" -eq 28 ]; then timed=true; else timed=false; fi
  if [ "$rc" -eq 0 ] && [ "$status" = "200" ]; then ok=true; else ok=false; fi
  printf '{"probe":"pwa","utc":"%s","endpoint":"%s","http_status":"%s","seconds":%s,"timed_out":%s,"curl_exit":%s,"ok":%s}\n' \
    "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$name" "$status" "$seconds" "$timed" "$rc" "$ok"
}

probe_one health /health
probe_one history /api/history
