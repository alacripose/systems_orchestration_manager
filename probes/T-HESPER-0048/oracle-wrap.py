import subprocess
import sys

base = "/mnt/f/Documents/systems_orchestration_manager/probes/T-HESPER-0048"
script = sys.argv[1]
extra = sys.argv[2:]
extra = [('/mnt/' + a[0].lower() + '/' + a[2:].replace('\\', '/')) if (len(a) > 2 and a[1] == ':') else a.replace('\\', '/') for a in extra]
r = subprocess.run(
    ["/usr/local/bin/node"] + [script] + extra,
    cwd=base, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=240
)
if r.returncode != 0:
    sys.stderr.write(r.stderr or "oracle failed\n")
sys.stdout.write(r.stdout)
sys.exit(r.returncode)
