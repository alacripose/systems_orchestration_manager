#!/bin/sh
# Install the steering build on the real service and restart the isolated 8446 instance with it.
set -u
cd /srv/basement-chat || exit 1
echo "== build binary =="
sha256sum bb.new
echo "== 8443 service =="
systemctl stop popit-basement-chat
cp -f bb.new basement-chat-posix
systemctl start popit-basement-chat
sleep 3
systemctl is-active popit-basement-chat
sha256sum basement-chat-posix
echo "== 8446 instance =="
pid=$(pgrep -f "basement-chat-posix --host 127.0.0.1 --port 8446" || true)
if [ -n "$pid" ]; then kill "$pid"; sleep 1; fi
setsid nohup /srv/basement-chat/basement-chat-posix --host 127.0.0.1 --port 8446 \
  --web /srv/basement-chat/web --data /srv/basement-chat/probes/data-8446 \
  --secret /srv/basement-chat/secret --contract /srv/basement-chat/contract/civilian-contract.md \
  --origin https://127.0.0.1:8446 > /srv/basement-chat/probes/8446-new.log 2>&1 < /dev/null &
sleep 3
curl -sk https://127.0.0.1:8446/health | head -c 140
echo
echo "== tables =="
/usr/bin/sqlite3 -cmd ".timeout 3000" /srv/basement-chat/data/chat.db "select name from sqlite_master where type='table' and name='steering';"
