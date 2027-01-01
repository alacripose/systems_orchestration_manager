#!/bin/sh
# Keepalive for the family box reach route.
# cloudflared reconnects its own edges; this only restarts the unit when the
# tunnel reports no live edge connection (cloudflared_tunnel_ha_connections 0)
# on two checks in a row, and never while the box has no default route.
set -eu

METRICS="http://127.0.0.1:20241/metrics"
STATE="/run/family-box-reach-watchdog.fail"
UNIT="family-box-reach-tunnel.service"

if ! ip route show default | grep -q '^default'; then
  logger -t family-box-reach "no default route; skip restart"
  exit 0
fi

val="$(curl -fsS -m 5 "$METRICS" 2>/dev/null \
  | awk '/^cloudflared_tunnel_ha_connections/ { sub(/[^0-9].*$/, "", $2); print $2; exit }' || true)"

if [ -z "$val" ] || [ "$val" -eq 0 ] 2>/dev/null; then
  n=0
  [ -f "$STATE" ] && n="$(cat "$STATE")"
  n=$((n + 1))
  echo "$n" > "$STATE"
  logger -t family-box-reach "edge connections=${val:-unreadable} failed checks=$n"
  if [ "$n" -ge 2 ]; then
    logger -t family-box-reach "restarting $UNIT after $n failed checks"
    systemctl restart "$UNIT"
    echo 0 > "$STATE"
  fi
else
  rm -f "$STATE"
fi
