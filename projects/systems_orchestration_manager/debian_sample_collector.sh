#!/bin/sh
# T-SABLE-0066 Debian sample collector: prints one JSON object with the named alert fields.
# Runs on the Debian host through the door. Reads only. No secrets printed.

PROPS=/var/minecraft/server-26.4/server.properties
TICK=/mnt/f/Documents/systems_orchestration_manager/lives/sable/perf-monitor-drafts/debian-rcon-tick.sh
LOG=/srv/basement-chat/data/service.log
SERVICES="popit-basement-chat minecraft-26.4 basement-partner basement-name popit-basement-chat-tunnel"

load1=$(cut -d' ' -f1 /proc/loadavg)
mem_avail=$(awk '/^MemAvailable:/{print $2}' /proc/meminfo)
swap_free=$(awk '/^SwapFree:/{print $2}' /proc/meminfo)
root_used=$(df -P / | awk 'NR==2{gsub("%","",$5); print $5}')
tick_ms=0
tick_ok=false
tick_raw=""
if [ -x "$TICK" ] || [ -r "$TICK" ]; then
  tick_raw=$(/bin/sh "$TICK" 2>&1)
  parsed=$(printf '%s' "$tick_raw" | sed -n 's/.*Average time per tick: \([0-9][0-9.]*\)ms.*/\1/p' | head -n 1)
  if [ -n "$parsed" ]; then tick_ms=$parsed; tick_ok=true; fi
fi
all_active=true
for s in $SERVICES; do
  state=$(systemctl is-active "$s" 2>/dev/null)
  if [ "$state" != "active" ]; then all_active=false; fi
done
pwa_bad=false
if [ -r "$LOG" ] && grep -Eq 'database is locked|nonce-store-busy' "$LOG"; then pwa_bad=true; fi

printf '{"schema":"family.debian-sample/1","utc":"%s","load1":%s,"mem_available_kb":%s,"swap_free_kb":%s,"root_used_percent":%s,"tick_ms":%s,"tick_ok":%s,"services_all_active":%s,"pwa_log_bad":%s,"tick_raw":"%s"}\n' \
  "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$load1" "$mem_avail" "$swap_free" "$root_used" "$tick_ms" "$tick_ok" "$all_active" "$pwa_bad" "$(printf '%s' "$tick_raw" | tr '\n' ' ' | sed 's/\\/\\\\/g; s/"/\\"/g')"
