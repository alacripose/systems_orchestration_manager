#!/bin/sh
# FBDH-001: install the built harness, restart the live 8443 service, print the evidence.
set -u
cp /srv/basement-chat/bb.new /srv/basement-chat/basement-chat-posix.new
mv -f /srv/basement-chat/basement-chat-posix.new /srv/basement-chat/basement-chat-posix
systemctl restart popit-basement-chat
sleep 2
systemctl is-active popit-basement-chat
pid=$(systemctl show -p MainPID --value popit-basement-chat)
sha256sum /srv/basement-chat/basement-chat-posix /proc/"$pid"/exe
grep -c -e 'stopped the previous response' -e 'Honeypot behavior' -e 'previous response' /srv/basement-chat/contract/civilian-contract.md || true
/usr/bin/sqlite3 -cmd ".timeout 3000" -list /srv/basement-chat/data/chat.db "select id,role,origin from messages where id in (737,738); select count(*) from messages where role='user' and (content like '%stopped the previous response%' or content like '%do not continue%');"
curl -sk -o /dev/null -w 'page_http=%{http_code}\n' https://127.0.0.1:8443/
echo
