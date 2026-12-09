#!/bin/sh
# Persist the Debian kit's own reproduce result where it can be copied back as evidence.
cd /home/alacrity/cua-devkit || exit 1
python3 -m tools.cua_devkit.reproduce > /srv/basement-chat/probes/debian-kit-reproduce.txt 2>&1
printf '%s\n' "$?" > /srv/basement-chat/probes/debian-kit-reproduce.exit
