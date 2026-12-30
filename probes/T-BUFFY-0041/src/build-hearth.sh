#!/bin/bash
# Builds Hearth on Debian into the sandbox app folder. One translation unit, no object files.
set -eu
ROOT=/srv/external-family-chat-sandbox
/usr/bin/g++ -O2 -s -std=c++17 -Wall \
  -o "$ROOT/app/hearth-posix" \
  "$ROOT/app/hearth_posix.cpp" \
  -lssl -lcrypto -lsqlite3 -pthread
