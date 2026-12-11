#!/bin/sh
# Run one browser mode against the installed service. A fresh Chromium window (headless, same engine),
# a fresh profile, the served page, and the page's own signing key. Runs on the Debian host.
#
# Usage: 2026-12-10-page-ten.sh <ten|tabs> <out-json> <screenshot-dir> [url]
set -u
MODE=$1
OUT=$2
SHOTS=$3
URL=${4:-https://127.0.0.1:8443/}
PROFILE=/srv/basement-chat/incoming/chrome-page-$MODE
LOG=/srv/basement-chat/incoming/chrome-page-$MODE.log
mkdir -p "$SHOTS"
rm -rf "$PROFILE"
mkdir -p "$PROFILE"
/usr/bin/chromium --headless=new --no-sandbox --disable-gpu --disable-dev-shm-usage \
    --remote-debugging-port=9222 --user-data-dir="$PROFILE" \
    --ignore-certificate-errors --autoplay-policy=no-user-gesture-required \
    --no-first-run --no-default-browser-check --window-size=430,900 \
    about:blank > "$LOG" 2>&1 &
CPID=$!
sleep 2
node --experimental-websocket /srv/basement-chat/incoming/2026-12-10-page-ten.mjs "$URL" "$OUT" "$MODE" "$SHOTS"
RC=$?
kill "$CPID" 2>/dev/null
wait "$CPID" 2>/dev/null
echo "mode=$MODE rc=$RC out=$OUT shots=$SHOTS"
exit $RC
