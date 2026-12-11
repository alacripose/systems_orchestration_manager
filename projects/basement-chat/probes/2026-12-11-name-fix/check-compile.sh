#!/bin/bash
# Compile check for the harness source on the live Debian host. Copies the source to /tmp there,
# builds it with the same flags as build.sh, prints the result and deletes the copies. No install.
set -u
SRC=/f/Documents/systems_orchestration_manager/projects/basement-chat/server/posix/basement_chat_posix.cpp
HOST=$(tr -d '\r\n' </f/Documents/popit-shell/runlogs/toast/debian-host.txt)
MSYS2_ARG_CONV_EXCL='*' timeout 60 wsl.exe -d Debian -u root -- ssh -o BatchMode=yes -o ConnectTimeout=5 \
  -i /root/m0/id_ed25519 "root@$HOST" "cat > /tmp/bb.cpp" < "$SRC"
echo "copy-exit=$?"
MSYS2_ARG_CONV_EXCL='*' timeout 240 wsl.exe -d Debian -u root -- ssh -o BatchMode=yes -o ConnectTimeout=5 \
  -i /root/m0/id_ed25519 "root@$HOST" \
  'g++ -O2 -std=c++17 -Wall -o /tmp/bb /tmp/bb.cpp -lssl -lcrypto -lsqlite3 -pthread 2>&1; echo compile-exit=$?; ls -l /tmp/bb 2>/dev/null; rm -f /tmp/bb /tmp/bb.cpp'
