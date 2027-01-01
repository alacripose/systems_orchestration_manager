#!/bin/sh
# Seed the two owner cursors at boot so Marlowe and Oriel each get a session
# on DISPLAY :0 even before a client writes a new point.
# Existing files are left alone.
set -eu

RELAY="${1:-/var/lib/skydive-relay}"
HOSTS="$RELAY/hosts/debian"
mkdir -p "$HOSTS"
now="$(date -u +%Y-%m-%dT%H:%M:%SZ)"

for pair in "Marlowe 400 300" "Oriel 620 420"; do
  set -- $pair
  name="$1"; x="$2"; y="$3"
  f="$HOSTS/$name.json"
  [ -f "$f" ] && continue
  tmp="$f.tmp-$$"
  cat > "$tmp" <<EOF
{
  "schema": "openlock.skydive-relay-cursor/1",
  "host": "debian",
  "agent": "$name",
  "origin": "boot-seed",
  "x": $x,
  "y": $y,
  "screen": {"width": 1024, "height": 768},
  "bubble": null,
  "connected_at": "$now",
  "updated_at": "$now",
  "seq": $(date +%s%N),
  "released": false
}
EOF
  mv "$tmp" "$f"
done
