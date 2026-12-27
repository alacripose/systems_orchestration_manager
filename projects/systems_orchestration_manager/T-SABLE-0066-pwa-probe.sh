#!/bin/sh
# T-SABLE-0066 bounded pwa probe for the Debian Basement Chat service.
# Asks /health and /api/history on loopback. Records HTTP status, seconds and timeout.
# On a timeout it takes one small read-only snapshot: service process thread states,
# last log lines and database file states. No secrets printed. Each request has a hard time limit.
# Pass "snapshot" after the script path to force the same snapshot when no timeout occurs.

BASE=https://127.0.0.1:8443
MAX_SECONDS=8
CONNECT_SECONDS=3
LOG=/srv/basement-chat/data/service.log
DATA=/srv/basement-chat/data
SNAPSHOT_DONE=false
FORCE_SNAPSHOT=false
if [ "$1" = "snapshot" ]; then FORCE_SNAPSHOT=true; fi

snapshot() {
  SNAPSHOT_DONE=true
  trigger="$1"
  now=$(date -u +%Y-%m-%dT%H:%M:%SZ)
  pid=$(timeout 3 pgrep -f '/srv/basement-chat/basement-chat-posix' 2>/dev/null | head -n 1)
  thread_count=0
  thread_lines=""
  if [ -n "$pid" ]; then
    for t in /proc/$pid/task/*; do
      [ -d "$t" ] || continue
      thread_count=$((thread_count + 1))
      if [ "$thread_count" -le 12 ]; then
        tid=${t##*/}
        state=$(sed 's/^.*) //' "$t/stat" 2>/dev/null | cut -d' ' -f1)
        name=$(cat "$t/comm" 2>/dev/null)
        wchan=$(cat "$t/wchan" 2>/dev/null)
        thread_lines="${thread_lines}SNAPSHOT|thread|tid=$tid|state=$state|name=$name|wchan=$wchan
"
      fi
    done
  fi
  printf 'SNAPSHOT|utc=%s|trigger=%s|service=basement-chat-posix|pid=%s|thread_count=%s\n' "$now" "$trigger" "${pid:-none}" "$thread_count"
  printf '%s' "$thread_lines"
  if [ -r "$LOG" ]; then
    timeout 3 tail -n 8 "$LOG" 2>/dev/null | cut -c1-240 | sed 's/^/SNAPSHOT|log|/'
  else
    echo "SNAPSHOT|log|absent=$LOG"
  fi
  for f in chat.db chat.db-wal chat.db-shm; do
    if [ -e "$DATA/$f" ]; then
      meta=$(timeout 3 stat -c 'size=%s mtime=%Y' "$DATA/$f" 2>/dev/null)
      echo "SNAPSHOT|db|file=$f|$meta"
    else
      echo "SNAPSHOT|db|file=$f|absent"
    fi
  done
  echo "SNAPSHOT|end"
}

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
  if [ "$timed" = "true" ] && [ "$SNAPSHOT_DONE" = "false" ]; then
    snapshot "$name"
  fi
}

probe_one health /health
probe_one history /api/history
if [ "$FORCE_SNAPSHOT" = "true" ] && [ "$SNAPSHOT_DONE" = "false" ]; then
  snapshot "healthy"
fi
