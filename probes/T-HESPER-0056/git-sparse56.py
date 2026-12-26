import subprocess, sys, json
root = "/mnt/f/Documents/systems_orchestration_manager/lives/hesper/tree"
paths = sys.argv[1:]
r = subprocess.run(["git", "-C", root, "sparse-checkout", "add", "--skip-checks"] + paths, capture_output=True, text=True)
print(json.dumps({"exit": r.returncode, "paths": paths, "stdout": r.stdout, "stderr": r.stderr}))
sys.exit(r.returncode)
