#!/bin/bash
# Compile check for the harness source on the live Debian host. Stages the source on F:/Temp,
# copies it to the host's home, builds it there with the same flags as build.sh, prints the
# result and deletes every copy. No install. No /tmp path and no C: path is used.
set -u
SRC=/f/Documents/systems_orchestration_manager/projects/basement-chat/server/posix/basement_chat_posix.cpp
STAGE=/f/Temp
HOST=$(tr -d '\r\n' </f/Documents/popit-shell/runlogs/toast/debian-host.txt)
mkdir -p "$STAGE"
cp "$SRC" "$STAGE/bb.cpp"
MSYS2_ARG_CONV_EXCL='*' timeout 60 wsl.exe -d Debian -u root -- ssh -o BatchMode=yes -o ConnectTimeout=5 \
  -i /root/m0/id_ed25519 "root@$HOST" "cat > ~/bb.cpp" < "$STAGE/bb.cpp"
echo "copy-exit=$?"
MSYS2_ARG_CONV_EXCL='*' timeout 240 wsl.exe -d Debian -u root -- ssh -o BatchMode=yes -o ConnectTimeout=5 \
  -i /root/m0/id_ed25519 "root@$HOST" \
  'g++ -O2 -std=c++17 -Wall -o "$HOME/bb" "$HOME/bb.cpp" -lssl -lcrypto -lsqlite3 -pthread 2>&1; echo compile-exit=$?; ls -l "$HOME/bb" 2>/dev/null; rm -f "$HOME/bb" "$HOME/bb.cpp"'
rm -f "$STAGE/bb.cpp"
