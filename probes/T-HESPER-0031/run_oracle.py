import pathlib
import subprocess
import sys

ROOT = pathlib.Path("/mnt/f/Documents/systems_orchestration_manager/probes/T-HESPER-0031")
SRC = ROOT / "orig_inflate_harness.rs"
BIN = ROOT / "orig_inflate_harness"
CASES = ROOT / "cases.txt"

subprocess.run(
    ["rustc", "--edition=2021", str(SRC), "-O", "-o", str(BIN)],
    check=True,
)
out = subprocess.check_output([str(BIN), str(CASES)], text=True)
sys.stdout.write(out)
