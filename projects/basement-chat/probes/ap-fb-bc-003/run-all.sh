#!/bin/sh
# Run every browser item that needs a live turn, in order: five calls, the audio cases, then the restart leg.
cd /srv/basement-chat
probes/run-items.sh
probes/run-restart.sh
