#!/bin/bash
# Starts one Hearth quick tunnel and writes its current address to data/public-address.txt.
set -u
ROOT=/srv/external-family-chat-sandbox
LOG="$ROOT/logs/tunnel.log"
ADDR="$ROOT/data/public-address.txt"
mkdir -p "$ROOT/logs" "$ROOT/data"
/usr/local/bin/cloudflared tunnel --no-autoupdate --url https://127.0.0.1:8444 --no-tls-verify 2>&1 | while IFS= read -r line; do
  printf '%s\n' "$line" >> "$LOG"
  url=$(printf '%s\n' "$line" | /usr/bin/grep -oE 'https://[a-z0-9-]+\.trycloudflare\.com' | /usr/bin/head -n 1)
  if [ -n "$url" ]; then
    printf '%s\n' "$url" > "$ADDR"
  fi
done
