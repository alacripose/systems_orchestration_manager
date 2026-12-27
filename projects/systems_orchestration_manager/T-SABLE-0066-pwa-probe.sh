#!/bin/sh
# T-SABLE-0066 bounded pwa probe for the Debian Basement Chat service.
# Asks /health and /api/history on loopback. Records HTTP status, seconds and timeout.
# Every endpoint row records service open file counts for chat.db, chat.db-wal, chat.db-shm and total fds.
# The loop runs until it sees one healthy sample and one stall sample, with a hard stop at 12 tries.
# On a timeout it takes one small read-only stall snapshot (first timeout).
# With the optional "snapshot" arg it takes one healthy snapshot on the first clean sample.
# Snapshots record thread states, service open files, fdinfo, /proc/locks, last log lines,
# database file states, load, iowait and git D-state.
# No secrets printed. Each request has a hard time limit.

BASE=https://127.0.0.1:8443
MAX_SECONDS=8
CONNECT_SECONDS=3
LOG=/srv/basement-chat/data/service.log
DATA=/srv/basement-chat/data
FORCE_SNAPSHOT=false
if [ "$1" = "snapshot" ]; then FORCE_SNAPSHOT=true; fi
STALL_SNAPSHOT_DONE=false
HEALTHY_SNAPSHOT_DONE=false
MAX_TRIES=12

service_pid_now() {
  timeout 3 pgrep -f '/srv/basement-chat/basement-chat-posix' 2>/dev/null | head -n 1
}

read_handles() {
  HPID=$(service_pid_now)
  HDB=0
  HWAL=0
  HSHM=0
  HTOT=0
  if [ -n "$HPID" ] && [ -d "/proc/$HPID/fd" ]; then
    for l in /proc/$HPID/fd/*; do
      [ -L "$l" ] || continue
      HTOT=$((HTOT + 1))
      target=$(readlink "$l" 2>/dev/null)
      case "$target" in
        */chat.db) HDB=$((HDB + 1));;
        */chat.db-wal) HWAL=$((HWAL + 1));;
        */chat.db-shm) HSHM=$((HSHM + 1));;
      esac
    done
  fi
}

snapshot() {
  trigger="$1"
  STALL_SNAPSHOT_DONE=true
  now=$(date -u +%Y-%m-%dT%H:%M:%SZ)
  load1=$(cut -d' ' -f1 /proc/loadavg 2>/dev/null)
  c1=$(awk '/^cpu /{t=$2+$3+$4+$5+$6+$7+$8+$9; printf "%s %s", t, $6}' /proc/stat 2>/dev/null)
  sleep 1
  c2=$(awk '/^cpu /{t=$2+$3+$4+$5+$6+$7+$8+$9; printf "%s %s", t, $6}' /proc/stat 2>/dev/null)
  iowait=$(awk -v "a=$c1" -v "b=$c2" 'BEGIN{split(a,x," "); split(b,y," "); dt=y[1]-x[1]; if(dt<1)dt=1; printf "%.1f", (y[2]-x[2])/dt*100}')
  git_dstate=$(timeout 3 ps -eo stat=,comm= 2>/dev/null | awk '$1 ~ /^D/ && $2=="git" {n++} END{print n+0}')
  read_handles
  pid=$HPID
  hdb=$HDB; hwal=$HWAL; hshm=$HSHM; htot=$HTOT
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
  printf 'SNAPSHOT|utc=%s|trigger=%s|service=basement-chat-posix|pid=%s|thread_count=%s|load1=%s|iowait_percent=%s|iowait_seconds=1|git_dstate=%s|fds_db=%s|fds_wal=%s|fds_shm=%s|fds_total=%s\n' "$now" "$trigger" "${pid:-none}" "$thread_count" "${load1:-0}" "${iowait:-0}" "$git_dstate" "$hdb" "$hwal" "$hshm" "$htot"
  printf '%s' "$thread_lines"
  if [ -n "$pid" ]; then
    timeout 3 find /proc/$pid/task/*/fd -maxdepth 1 -lname '*/chat.db*' -printf '%l\n' 2>/dev/null | sort | uniq -c | while read n path; do
      echo "SNAPSHOT|thread_open|count=$n|path=$path"
    done
    timeout 3 find /proc/$pid/fd -maxdepth 1 -lname '/srv/basement-chat/data/*' -printf 'SNAPSHOT|service_open|fd=%f|path=%l\n' 2>/dev/null | head -n 20
    nfd=0
    for fd in /proc/$pid/fd/*; do
      [ -L "$fd" ] || continue
      target=$(readlink "$fd" 2>/dev/null)
      case "$target" in
        */chat.db|*/chat.db-wal|*/chat.db-shm)
          nfd=$((nfd + 1))
          if [ "$nfd" -le 30 ]; then
            fnum=${fd##*/}
            info=$(timeout 3 awk '/^(pos|flags|mnt_id|ino|lock):/ {gsub(/^[ \t]+|[ \t]+$/,"",$0); if (seen++) printf ";"; printf "%s", $0}' "/proc/$pid/fdinfo/$fnum" 2>/dev/null)
            echo "SNAPSHOT|fdinfo|fd=$fnum|path=$target|$info"
          fi
          ;;
      esac
    done
  fi
  inos=$(timeout 3 stat -c %i "$DATA/chat.db" "$DATA/chat.db-wal" "$DATA/chat.db-shm" 2>/dev/null | tr '\n' ' ')
  lock_lines=$(timeout 3 awk -v pid="${pid:-0}" -v ino="$inos" 'BEGIN{n=split(ino,a," "); for(i=1;i<=n;i++){ if(a[i]!=""){want[a[i]]=1; pat=pat (pat==""?"":"|") ":" a[i] " "}}} { if (index($0," " pid " ")>0 || (pat!="" && $0 ~ pat)) print "SNAPSHOT|lock|" $0 }' /proc/locks 2>/dev/null | head -n 60)
  lock_count=$(printf '%s\n' "$lock_lines" | awk 'NF{n++} END{print n+0}')
  echo "SNAPSHOT|locks|count=$lock_count|source=/proc/locks|filter=service_pid_or_chatdb_inode"
  if [ -n "$lock_lines" ]; then printf '%s\n' "$lock_lines"; fi
  timeout 3 find /proc/[0-9]*/fd -maxdepth 1 -lname '*/chat.db*' -printf 'SNAPSHOT|holder|fdpath=%p|target=%l\n' 2>/dev/null | head -n 40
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
  read_handles
  printf '{"probe":"pwa","utc":"%s","endpoint":"%s","http_status":"%s","seconds":%s,"timed_out":%s,"curl_exit":%s,"ok":%s,"service_pid":%s,"fds_db":%s,"fds_wal":%s,"fds_shm":%s,"fds_total":%s}\n' \
    "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$name" "$status" "$seconds" "$timed" "$rc" "$ok" "${HPID:-0}" "$HDB" "$HWAL" "$HSHM" "$HTOT"
  if [ "$timed" = "true" ]; then SAMPLE_TIMED=true; fi
  if [ "$timed" = "true" ] && [ "$STALL_SNAPSHOT_DONE" = "false" ]; then
    snapshot "$name"
  fi
}

healthy_seen=false
stall_seen=false
tries_run=0
try=1
while [ "$try" -le "$MAX_TRIES" ]; do
  tries_run=$try
  SAMPLE_TIMED=false
  probe_one health /health
  probe_one history /api/history
  read_handles
  if [ "$SAMPLE_TIMED" = "true" ]; then
    stall_seen=true
    sample_kind=stall
  else
    healthy_seen=true
    sample_kind=healthy
    if [ "$FORCE_SNAPSHOT" = "true" ] && [ "$HEALTHY_SNAPSHOT_DONE" = "false" ]; then
      snapshot "healthy-at-$sample_kind"
      HEALTHY_SNAPSHOT_DONE=true
    fi
  fi
  printf 'SAMPLE|try=%s|utc=%s|kind=%s|service_pid=%s|fds_db=%s|fds_wal=%s|fds_shm=%s|fds_total=%s|healthy_seen=%s|stall_seen=%s\n' \
    "$try" "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$sample_kind" "${HPID:-0}" "$HDB" "$HWAL" "$HSHM" "$HTOT" "$healthy_seen" "$stall_seen"
  if [ "$healthy_seen" = "true" ] && [ "$stall_seen" = "true" ]; then break; fi
  try=$((try + 1))
done
printf 'LOOP_DONE|tries=%s|healthy_seen=%s|stall_seen=%s|max_tries=%s\n' "$tries_run" "$healthy_seen" "$stall_seen" "$MAX_TRIES"
