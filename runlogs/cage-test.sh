#!/bin/bash
# Can the family's containment primitive keep a GPU-rendered app in place?
#
# This tests the three claims the renderer question depends on, in order:
#   1. a process can be contained and still see its own files
#   2. the cage cannot see what it is not given
#   3. the GPU survives containment, which is what makes Dzn useful here
echo "--- 1. containment works at all ---"
mkdir -p /tmp/keepme && echo "still-here" > /tmp/keepme/marker.txt
bwrap --dev-bind / / --tmpfs /tmp/cage sh -c 'echo "  reads outside cage: $(cat /tmp/keepme/marker.txt)"' 2>&1 | sed 's/^/  /'
echo "bwrap exit: $?"

echo "--- 2. the cage cannot see what it is not given ---"
bwrap --dev-bind / / --tmpfs /tmp/cage --tmpfs /tmp/hidden sh -c 'echo "  cage sees: $(ls /tmp/cage | wc -l) entries"' 2>&1 | sed 's/^/  /'

echo "--- 3. does the GPU survive containment? ---"
bwrap --dev-bind / / --dev /dev sh -c 'test -e /dev/dxg && echo "  /dev/dxg visible inside the cage" || echo "  /dev/dxg ABSENT inside the cage"' 2>&1 | sed 's/^/  /'

echo "--- 4. can a contained process enumerate the Dzn renderer? ---"
bwrap --dev-bind / / --dev /dev sh -c 'test -e /usr/share/vulkan/icd.d/dzn_icd.x86_64.json && echo "  Dzn ICD visible inside the cage"' 2>&1 | sed 's/^/  /'

echo "--- 5. what Proton would need that is NOT here ---"
for t in pressure-vessel-unruntime wine wine64 steam-runtime-launch-client; do
    if command -v "$t" >/dev/null 2>&1; then echo "  present: $t"; else echo "  absent:  $t"; fi
done
