#!/bin/sh
# Direct route test: create one real turn, POST two steering rows, list them, and show the binary that serves them.
B=https://127.0.0.1:8446
ID="t-route-$(date +%s)"
echo "== binary =="
pid=$(pgrep -f "port 8446" | head -1)
[ -n "$pid" ] && readlink -f "/proc/$pid/exe" && sha256sum "/proc/$pid/exe"
echo "== turn =="
curl -sk -X POST "$B/api/chat" -H 'Content-Type: application/json' \
  -d "{\"text\":\"Use the sh tool once. Run this exact command: sleep 5.\",\"turn\":\"$ID\"}"
echo
sleep 1
for k in 1 2; do
  code=$(curl -sk -o "/srv/basement-chat/probes/route-$k.json" -w '%{http_code}' \
    -X POST "$B/api/turn/$ID/steer" -H 'Content-Type: application/json' \
    -d "{\"steer\":\"st-route-$k\",\"text\":\"Steering test $k\"}")
  echo "steer$k=$code $(cat "/srv/basement-chat/probes/route-$k.json")"
done
echo "== listing =="
curl -sk "$B/api/turn/$ID/steering?after=0"
echo
