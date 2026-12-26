import subprocess
import sys

tree = "/mnt/f/Documents/systems_orchestration_manager/lives/hesper/tree"
for path in ["blood/store", "probes/T-HESPER-0051"]:
    r = subprocess.run(["git", "-C", tree, "sparse-checkout", "add", path], capture_output=True, text=True)
    print("sparse", path, "exit", r.returncode)
    if r.returncode != 0:
        print(r.stderr.strip())
        sys.exit(r.returncode)
