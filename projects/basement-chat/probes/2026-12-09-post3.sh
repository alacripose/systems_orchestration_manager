#!/bin/sh
# Post one three-call turn to the served unit. The text lives in this file so no shell parses its punctuation.
exec /srv/basement-chat/probes/2026-12-09-turn-on.sh 8443 "Use the sh tool for three calls, one per message: 1) hostname 2) date -u 3) pwd. Begin the sentence before each call with one state in square brackets, and use a different state for each call. Say one sentence after each result."
