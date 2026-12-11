#!/bin/sh
# Builds the patched source on the Debian host into incoming/, never into server/ or web/.
set -eu
cd /srv/basement-chat/incoming/rehearse
g++ -O2 -std=c++17 -o bb-paint patched.cpp -lssl -lcrypto -lsqlite3 -pthread 2> build.log
echo "compile-exit=$?"
tail -3 build.log
ls -l bb-paint
