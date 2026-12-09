#!/bin/sh
# One real tool call that takes longer than the 150 s label threshold, so the state line can be read while the
# call is open. The command is the tool's own work, not a harness pause.
exec /srv/basement-chat/probes/2026-12-09-turn-on.sh 8443 "Use the sh tool once. Run this exact command: sleep 160. Write one sentence before the call that begins with [Thoughtful]. Say one sentence after the result."
