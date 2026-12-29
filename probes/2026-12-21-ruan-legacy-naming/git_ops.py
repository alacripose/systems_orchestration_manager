import json
import subprocess

G = "/mnt/f/Documents/systems_orchestration_manager"
WT = G + "/lives/ruan/legacy-naming-round-1"
out = []

def run(args):
    p = subprocess.run(["git", "-c", "safe.directory=*"] + args, capture_output=True, text=True)
    out.append({"args": args, "code": p.returncode, "stdout": p.stdout[-1500:], "stderr": p.stderr[-1500:]})
    return p.returncode

run(["-C", G, "worktree", "prune"])
run(["-C", G, "branch", "-D", "ruan/legacy-naming-round-1"])
run(["-C", G, "branch", "-D", "ruan/legacy-thread-survey"])
if run(["-C", G, "worktree", "add", "--no-checkout", "-b", "ruan/legacy-naming-round-1", WT, "main"]) == 0:
    run(["-C", WT, "sparse-checkout", "init", "--cone"])
    run(["-C", WT, "sparse-checkout", "set", "tickets", "registers", "probes/2026-12-21-ruan-legacy-naming"])
    run(["-C", WT, "checkout"])
print(json.dumps(out, indent=2))
