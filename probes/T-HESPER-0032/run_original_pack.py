import hashlib
import json
import pathlib
import subprocess
import sys

BASE = pathlib.Path("/mnt/f/Documents/systems_orchestration_manager")
ROOT = BASE / "probes/T-HESPER-0032"
SRC = ROOT / "orig_pack_vpk.py"
OUTDIR = ROOT / "oracle-outs"
OUTDIR.mkdir(parents=True, exist_ok=True)


def norm(text: str) -> str:
    return text.replace(str(BASE), "<ROOT>").replace("\\", "/")


for line in (ROOT / "cases.txt").read_text().splitlines():
    if not line.strip():
        continue
    parts = line.split("|")
    label = parts[0]
    n = int(parts[1])
    args = parts[2:2 + n]
    outpath = None
    realargs = []
    for arg in args:
        if arg.startswith("OUT/"):
            outpath = OUTDIR / arg[4:]
            if outpath.exists():
                outpath.unlink()
            realargs.append(str(outpath))
        else:
            realargs.append(str(ROOT / arg))
    proc = subprocess.run([sys.executable, str(SRC)] + realargs,
                          capture_output=True, text=True)
    exists = bool(outpath and outpath.exists())
    data = outpath.read_bytes() if exists else b""
    row = {
        "label": label,
        "exit": proc.returncode,
        "stdout": norm(proc.stdout),
        "stderr": norm(proc.stderr),
        "out_exists": exists,
        "outlen": len(data),
        "outsha256": hashlib.sha256(data).hexdigest() if exists else "",
    }
    print(json.dumps(row, sort_keys=True))
