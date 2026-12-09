#!/bin/sh
# Start the harness instances the stream-cut probe needs. Each one owns a data directory inside the project, a
# port and a log; the served unit on 8443 is not touched. Build output and artifacts stay under /srv/basement-chat.
set -u
BIN=/srv/basement-chat/basement-chat-posix
WEB=/srv/basement-chat/web
SECRET=/srv/basement-chat/secret
CONTRACT=/srv/basement-chat/contract/civilian-contract.md
CERT=/srv/basement-chat/data/basement-chat-cert.pem
KEY=/srv/basement-chat/data/basement-chat-key.pem
for p in 8445 8446 8447; do
    d=/srv/basement-chat/probes/data-$p
    rm -rf "$d"
    mkdir -p "$d"
    cp "$CERT" "$d/basement-chat-cert.pem"
    [ -f "$KEY" ] && cp "$KEY" "$d/basement-chat-key.pem"
done
# 8445: every 200 is cut by 60 bytes, so the recovery path is the path taken.
BASEMENT_CHAT_TRUNCATE=60 BASEMENT_CHAT_TRUNCATE_ALWAYS=1 BASEMENT_CHAT_DUMP=1 \
    setsid nohup "$BIN" --host 127.0.0.1 --port 8445 --web "$WEB" --data /srv/basement-chat/probes/data-8445 \
    --secret "$SECRET" --contract "$CONTRACT" --origin https://127.0.0.1:8445 \
    > /srv/basement-chat/probes/cut-8445.log 2>&1 < /dev/null &
# 8446: a whole provider, with the request body kept, to show what the model was sent.
BASEMENT_CHAT_DUMP=1 \
    setsid nohup "$BIN" --host 127.0.0.1 --port 8446 --web "$WEB" --data /srv/basement-chat/probes/data-8446 \
    --secret "$SECRET" --contract "$CONTRACT" --origin https://127.0.0.1:8446 \
    > /srv/basement-chat/probes/dump-8446.log 2>&1 < /dev/null &
# 8447: a 200 that carries nothing at all; the turn must fail and show no fragment.
BASEMENT_CHAT_EMPTY=1 \
    setsid nohup "$BIN" --host 127.0.0.1 --port 8447 --web "$WEB" --data /srv/basement-chat/probes/data-8447 \
    --secret "$SECRET" --contract "$CONTRACT" --origin https://127.0.0.1:8447 \
    > /srv/basement-chat/probes/empty-8447.log 2>&1 < /dev/null &
sleep 1
for p in 8445 8446 8447; do
    printf '%s ' "$p"
    curl -sk "https://127.0.0.1:$p/api/state" | head -c 120
    echo
done
