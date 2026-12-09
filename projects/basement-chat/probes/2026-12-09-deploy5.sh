#!/bin/sh
# Build the one-call-per-message rule, install it, restart, then a turn of three different acts. A different
# state per act is the model's choice; a failed act gives it a real reason to pick a different one.
cd /srv/basement-chat || exit 1
./build.sh > probes/build.log 2>&1
grep -c ' error' probes/build.log
install -m755 bb.new basement-chat-posix
systemctl restart popit-basement-chat
sleep 5
systemctl is-active popit-basement-chat
probes/2026-12-09-turn-on.sh 8443 "Use the sh tool for three calls, one call per message. Call 1: hostname. Call 2: false (this one fails on purpose). Call 3: pwd. Begin every sentence before a call with one state in square brackets, and pick the state that fits that call's own work, not the call before it."
