import subprocess
import sys
r = subprocess.run(["git", "-C", "/mnt/f/Documents/systems_orchestration_manager/lives/hesper/tree", "sparse-checkout", "add", "--skip-checks", sys.argv[1]], capture_output=True, text=True)
sys.stdout.write(r.stdout or "")
sys.stderr.write(r.stderr or "")
sys.exit(r.returncode)
