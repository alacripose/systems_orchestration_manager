#!/bin/sh
# Two calls with two states the model picks itself.
exec /srv/basement-chat/probes/2026-12-09-turn-on.sh 8443 "Use the sh tool for two calls, one per message. 1) run hostname, and begin the sentence before it with [Thoughtful]. 2) run date -u, and begin the sentence before it with [Playful]. Say one sentence after each result."
