#!/bin/bash
# Run the GPU fill probe and report exactly what came back.
#
# The point is the pixels, not the exit code. A probe that says "held" while the readback buffer is
# empty is the failed-read-reports-success pattern, so this checks the bytes.
set -u
SWF="$HOME/swf-shokado/swf"
OUT="$SWF/frames"
mkdir -p "$OUT"

echo "--- rebuild the probe in the guest ---"
gcc -O1 -o "$SWF/nvbridge-fill" "$SWF/nvbridge_fill.c" -lvulkan 2>&1 | head -10
echo "build exit: $?"

# The geometry: the project's own tessellator writes triangles.bin. Use it if it is there.
TRI="/mnt/f/Documents/systems_orchestration_manager/projects/swf-cell-runtime/reports/triangles.bin"
if [ ! -f "$TRI" ]; then
    echo "no triangles.bin at $TRI"
    echo "looking for any produced geometry:"
    ls -1 /mnt/f/Documents/systems_orchestration_manager/projects/swf-cell-runtime/reports/*.bin 2>/dev/null | head -5
fi

echo
echo "--- run the draw ---"
RGBA="$OUT/frame-gpu.rgba"
"$SWF/nvbridge-fill" "$SWF/fill.vert.spv" "$SWF/fill.frag.spv" \
    "$TRI" "$RGBA" 320 240 2>&1 | tail -20
echo "run exit: $?"

echo
echo "--- did pixels actually arrive? ---"
if [ -f "$RGBA" ]; then
    SIZE=$(stat -c%s "$RGBA")
    echo "rgba bytes: $SIZE  (320*240*4 = 307200 expected)"
    echo "distinct 4-byte pixel values:"
    od -An -tu1 -w4 "$RGBA" | sort -u | wc -l
    echo "first four pixels:"
    od -An -tu1 -w4 -N16 "$RGBA"
    echo "non-zero bytes: $(tr -d '\000' < "$RGBA" | wc -c)"
else
    echo "NO RGBA FILE PRODUCED"
fi
