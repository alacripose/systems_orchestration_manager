#!/bin/sh
# Install the fixed binary on the service that the app's page talks to (port 8443).
# Backs up the binary, the source and the web files first, stops the unit, installs that exact binary,
# starts it, and prints what the running process is. Runs on the Debian host as root.
set -eu
STAMP=$(date -u +%Y%m%dT%H%M%SZ)
SAVE=/srv/basement-chat/runlogs/deploy/$STAMP
mkdir -p "$SAVE"
cd /srv/basement-chat
cp -a basement-chat-posix "$SAVE/basement-chat-posix"
cp -a server/posix/basement_chat_posix.cpp "$SAVE/basement_chat_posix.cpp"
cp -a web "$SAVE/web"
echo "backup=$SAVE"
echo "before_binary_sha256=$(sha256sum basement-chat-posix | cut -d' ' -f1)"

# The source the installed binary is built from goes in beside it, so the host's source is what runs.
cp -f /srv/basement-chat/incoming/basement_chat_posix.fixed.cpp server/posix/basement_chat_posix.cpp
echo "source_sha256=$(sha256sum server/posix/basement_chat_posix.cpp | cut -d' ' -f1)"

systemctl stop popit-basement-chat
echo "stop_exit=$?"
install -m 755 /srv/basement-chat/incoming/bb.fixed basement-chat-posix
echo "install_exit=$?"
echo "installed_binary_sha256=$(sha256sum basement-chat-posix | cut -d' ' -f1)"
systemctl start popit-basement-chat
echo "start_exit=$?"
sleep 3
echo "active=$(systemctl is-active popit-basement-chat)"
PID=$(systemctl show -p MainPID --value popit-basement-chat)
echo "main_pid=$PID"
echo "running_exe_sha256=$(sha256sum "/proc/$PID/exe" | cut -d' ' -f1)"
systemctl show -p ExecMainStartTimestamp -p NRestarts popit-basement-chat
echo "page_http=$(curl -sk -o /dev/null -w '%{http_code}' https://127.0.0.1:8443/)"
echo "health=$(curl -sk https://127.0.0.1:8443/health)"
echo "binary_has_turn_no_act=$(strings basement-chat-posix | grep -c 'turn-no-act')"
echo "binary_has_final_round=$(strings basement-chat-posix | grep -c 'tool-call budget for this turn is spent')"
echo "binary_has_whole_body=$(strings basement-chat-posix | grep -c 'every decoded byte')"
