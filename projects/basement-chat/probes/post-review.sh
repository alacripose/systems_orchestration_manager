#!/bin/sh
# Ask the Basement Chat civilian, in its own session, to review the records that were copied to its host.
exec /srv/basement-chat/probes/2026-12-09-turn-on.sh 8443 "Read these three files on this host with the sh tool: /srv/basement-chat/probes/fwca-001-a/PROBE-REGISTER.md, /srv/basement-chat/probes/fwca-001-a/coverage.json and /srv/basement-chat/probes/fwca-001-a/README.md. Then reply with a short independent review: which claims the files support, which claims they do not support, and any contradiction you find. Do not change any file."
