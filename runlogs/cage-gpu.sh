#!/bin/bash
# The GPU survives containment only if /dev is dev-bound rather than re-created.
#
# The previous run showed /dev/dxg ABSENT inside the cage with `--dev /dev`, which creates a fresh
# minimal /dev. That is not "containment breaks the GPU"; it is the wrong flag. This tests which flag
# actually carries the device through, because the whole renderer question depends on it.
echo "--- --dev /dev (fresh minimal /dev) ---"
bwrap --dev-bind / / --dev /dev sh -c 'test -e /dev/dxg && echo "  dxg visible" || echo "  dxg ABSENT"'

echo "--- --dev-bind /dev /dev (pass the real /dev through) ---"
bwrap --dev-bind / / --dev-bind /dev /dev sh -c 'test -e /dev/dxg && echo "  dxg visible" || echo "  dxg ABSENT"'

echo "--- and can a contained process actually open the device? ---"
bwrap --dev-bind / / --dev-bind /dev /dev sh -c 'head -c 0 /dev/dxg 2>&1 && echo "  /dev/dxg opens" || echo "  open failed"'

echo "--- does the cage keep the host filesystem in place? ---"
bwrap --dev-bind / / --dev-bind /dev /dev sh -c 'ls -1 /usr/lib/x86_64-linux-gnu/libvulkan_dzn.so && echo "  dzn lib reachable"'

echo "--- and can it be given a private /tmp while keeping everything else? ---"
mkdir -p /tmp/outside-marker && echo visible > /tmp/outside-marker/f.txt
bwrap --dev-bind / / --dev-bind /dev /dev --tmpfs /tmp sh -c 'test -e /tmp/outside-marker/f.txt && echo "  /tmp NOT isolated" || echo "  /tmp isolated, rest in place"'
