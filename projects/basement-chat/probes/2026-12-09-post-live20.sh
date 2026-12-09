#!/bin/sh
# One real call that is still open when a second page boots, so the live label can be read mid-call.
exec /srv/basement-chat/probes/2026-12-09-turn-on.sh 8443 "Use the sh tool once. Run this exact command: sleep 20. Write one short sentence before the call that begins with [Thoughtful]."
