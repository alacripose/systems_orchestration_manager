import pathlib
import subprocess
import sys
import zlib

ROOT = pathlib.Path("/mnt/f/Documents/systems_orchestration_manager/probes/T-HESPER-0031")
SRC = ROOT / "orig_inflate_harness.rs"
BIN = ROOT / "orig_inflate_harness"

subprocess.run(
    ["rustc", "--edition=2021", str(SRC), "-O", "-o", str(BIN)],
    check=True,
)
real = subprocess.check_output([str(BIN), "gen"], text=True)
lines = [line for line in real.splitlines() if line.strip()]

# Edge inputs implied by testport1 src/inflate.rs. The large input uses
# Debian Python zlib 1.3.1 at level 6; only the decoded plaintext is compared.
sample = b"the cell runtime plays a swf file, not a picture of one"
large = zlib.compress(b"a" * 4096, 6)
lines.append("edge-empty-zlib|zlib|1048576|")
lines.append("edge-short-five-zlib|zlib|1048576|7801000000")
lines.append("edge-bad-method|zlib|1048576|790000000000")
lines.append("edge-header-check-failed|zlib|1024|780100000000")
lines.append("edge-preset-dictionary|zlib|1048576|78bb00000000")
lines.append("edge-block-type-refused|zlib|1048576|78010700000000")
lines.append("edge-stored-length-mismatch|zlib|1048576|78010100000000000000")
lines.append("edge-output-limit|zlib|10|7801013700c8ff" + sample.hex() + "2d8b13b1")
lines.append("edge-truncated-deflate|zlib|1048576|7801013700c8ff" + sample[:20].hex())
lines.append("edge-distance-refused|zlib|1048576|780103022d8b13b1")
lines.append("edge-bad-huffman|zlib|1048576|780105c001040000000010" + "00" * 42 + "80022d8b13b1")
lines.append("edge-large-4096|zlib|1048576|" + large.hex())
lines.append("edge-large-over-limit|zlib|4095|" + large.hex())
lines.append("edge-raw-empty|raw|1048576|")
lines.append("edge-raw-bad-block-type|raw|1048576|07")
lines.append("edge-raw-truncated|raw|1048576|01")
lines.append("edge-python-level6-literal|zlib|1048576|" + zlib.compress(b"abc123", 6).hex())

sys.stdout.write("\n".join(lines) + "\n")
