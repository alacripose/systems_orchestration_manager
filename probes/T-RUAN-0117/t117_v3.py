import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import blake3

base = Path(sys.argv[1])
mode = sys.argv[2]
lane = base / "probes/T-RUAN-0117"
wt = base / "lives/ruan/t-ruan-0057-llvm-install"
gitdir = base / ".git/worktrees/t-ruan-0057-llvm-install"
git = ["git", "-c", "core.autocrlf=true", "--git-dir", str(gitdir), "--work-tree", str(wt)]
env = {"GIT_TERMINAL_PROMPT": "0", "PATH": "/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin"}
IMAGE_EXTS = (".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp", ".tif", ".tiff", ".ico", ".svg", ".psd")


def digest(data):
    return "blake3:" + blake3.blake3(data).hexdigest()


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def run_git(args, timeout=120):
    done = subprocess.run([*git, *args], capture_output=True, text=True, env=env, timeout=timeout)
    return {"exit": done.returncode, "stdout": done.stdout, "stderr": done.stderr}


def is_input_tree(rel):
    return rel == "projects/swf-cell-runtime/input" or rel.startswith("projects/swf-cell-runtime/input/")


JOB = """  asset-gate:
    name: asset gate
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0

      - name: no swf files or swf extraction content
        run: |
          set -euo pipefail
          base=""
          if [ "${{ github.event_name }}" = "pull_request" ]; then
            base="${{ github.event.pull_request.base.sha }}"
          else
            base="${{ github.event.before }}"
          fi
          if [ -z "$base" ] || [ "$base" = "0000000000000000000000000000000000000000" ]; then
            mapfile -d '' paths < <(git ls-files -z)
          else
            mapfile -d '' paths < <(git diff --name-only -z --diff-filter=ACMR "$base" HEAD)
          fi
          if [ ${#paths[@]} -eq 0 ]; then
            echo "asset-gate-held: true checked=0 refused=0"
            exit 0
          fi
          bash tools/asset_gate.sh "${paths[@]}"

"""

if mode == "audit":
    tracked = run_git(["ls-files"])["stdout"].splitlines()
    buckets = {
        "office_tree": lambda rel: not rel.startswith("projects/"),
        "projects_swf_cell_runtime": lambda rel: rel.startswith("projects/swf-cell-runtime/"),
        "other_projects": lambda rel: rel.startswith("projects/") and not rel.startswith("projects/swf-cell-runtime/"),
    }
    rows = {}
    for name, pred in buckets.items():
        targets = {"swf": {"count": 0, "bytes": 0}, "input_tree": {"count": 0, "bytes": 0}, "extraction_images": {"count": 0, "bytes": 0}}
        for rel in tracked:
            if not pred(rel):
                continue
            size = os.stat(wt / rel).st_size
            low = rel.lower()
            in_swf = low.endswith(".swf")
            in_input = is_input_tree(rel)
            in_image = in_input and low.endswith(IMAGE_EXTS)
            if in_swf:
                targets["swf"]["count"] += 1
                targets["swf"]["bytes"] += size
            if in_input:
                targets["input_tree"]["count"] += 1
                targets["input_tree"]["bytes"] += size
            if in_image:
                targets["extraction_images"]["count"] += 1
                targets["extraction_images"]["bytes"] += size
        rows[name] = targets
    vpk = [p for p in tracked if p.lower().endswith(".vpk")]
    dll = [p for p in tracked if p.lower().endswith(".dll")]
    dll_outside_input = [p for p in dll if not is_input_tree(p)]
    out = {
        "ticket": "T-RUAN-0117",
        "time_utc": now(),
        "tracked_files": len(tracked),
        "counts_and_bytes": rows,
        "vpk_candidates": vpk[:20],
        "dll_candidates": dll[:20],
        "vpk_total": len(vpk),
        "dll_total": len(dll),
        "dll_outside_input": dll_outside_input[:20],
        "held": True,
    }
    (lane / "evidence/asset-audit-v3-t117.json").write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2, sort_keys=True))
elif mode == "build":
    gate_bytes = (lane / "asset_gate_v3.sh.txt").read_bytes()
    gate_target = wt / "tools/asset_gate.sh"
    gate_target.parent.mkdir(parents=True, exist_ok=True)
    gate_target.write_bytes(gate_bytes)
    allow_target = wt / "tools/asset_allowlist.tsv"
    removed = False
    if allow_target.exists():
        allow_target.unlink()
        removed = True
    ci_path = wt / ".github/workflows/ci.yml"
    ci_text = ci_path.read_text(encoding="utf-8")
    sep = "\r\n" if "\r\n" in ci_text else "\n"
    job = JOB.replace("\n", sep)
    start_marker = sep + "  asset-gate:" + sep
    end_marker = sep + "  path-rule:" + sep
    if start_marker not in ci_text or end_marker not in ci_text:
        raise SystemExit("asset-gate or path-rule marker missing")
    before, rest = ci_text.split(start_marker, 1)
    _, after = rest.split(end_marker, 1)
    ci_text = before + sep + job + end_marker + after
    old_comment = "#   asset-gate      no input folder, no swf file, no game family, only allowlisted images"
    new_comment = "#   asset-gate      no swf files and no swf extraction content; other game files stay allowed"
    if old_comment in ci_text:
        ci_text = ci_text.replace(old_comment, new_comment, 1)
    elif new_comment not in ci_text:
        raise SystemExit("asset-gate comment line missing")
    ci_text = ci_text.replace("# Five jobs, each on a push to the branch and on a pull request to it:", "# Six jobs, each on a push to the branch and on a pull request to it:")
    ci_path.write_bytes(ci_text.encode("utf-8"))
    gate_text = gate_target.read_text(encoding="utf-8")
    ci_final = ci_path.read_text(encoding="utf-8")
    markers_clean = ("allowlist" not in gate_text.lower() and "allowlist" not in ci_final.lower() and "game-file" not in gate_text.lower())
    out = {
        "ticket": "T-RUAN-0117",
        "time_utc": now(),
        "gate_path": "tools/asset_gate.sh",
        "gate_bytes": len(gate_target.read_bytes()),
        "gate_digest": digest(gate_target.read_bytes()),
        "allowlist_removed": removed,
        "allowlist_exists": allow_target.exists(),
        "ci_path": ".github/workflows/ci.yml",
        "ci_bytes": len(ci_path.read_bytes()),
        "ci_digest": digest(ci_path.read_bytes()),
        "forbidden_markers_absent": markers_clean,
        "held": markers_clean and not allow_target.exists(),
    }
    (lane / "evidence/gate-build-v3-t117.json").write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2, sort_keys=True))
elif mode == "proof":
    audit = json.loads((lane / "evidence/asset-audit-v3-t117.json").read_text(encoding="utf-8"))
    dll_good = audit.get("dll_outside_input") or []
    vpk_path = audit["vpk_candidates"][0] if audit["vpk_candidates"] else "evidence/example.vpk"
    dll_path = dll_good[0] if dll_good else "evidence/example.dll"
    cases = [
        ("good-vpk", [vpk_path], 0),
        ("good-dll", [dll_path], 0),
        ("refused-swf", ["projects/swf-cell-runtime/input/swf1.swf"], 1),
        ("refused-input", ["projects/swf-cell-runtime/input/BTD5Dfree/Bloons TD 5 Deluxe/META-INF/AIR/application.xml"], 1),
        ("refused-extraction-image", ["projects/swf-cell-runtime/input/BTD5Dfree/Bloons TD 5 Deluxe/More Awesomeness/Wallpapers/Tech Tree Wallpaper/Tech Tree Wallpaper 1920x1080.jpg"], 1),
    ]
    rows = []
    for name, args, expected in cases:
        done = subprocess.run(["bash", "tools/asset_gate.sh", *args], cwd=str(wt), capture_output=True, text=True, timeout=120)
        rows.append({"name": name, "args": args, "expected_exit": expected, "exit": done.returncode, "stdout": done.stdout, "stderr": done.stderr})
    tracked_paths = run_git(["ls-files"])["stdout"].splitlines()
    all_done = subprocess.run(["bash", "tools/asset_gate.sh", *tracked_paths], cwd=str(wt), capture_output=True, text=True, timeout=300)
    all_row = {"name": "all-current-tracked-files", "args": ["<8424 tracked paths>"], "expected_exit": 1, "exit": all_done.returncode, "stdout": all_done.stdout, "stderr": all_done.stderr}
    out = {
        "ticket": "T-RUAN-0117",
        "time_utc": now(),
        "rows": rows,
        "all_tree": all_row,
        "held": all(r["exit"] == r["expected_exit"] for r in rows) and all_row["exit"] == 1,
    }
    (lane / "evidence/gate-proof-v3-t117.json").write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2, sort_keys=True))
else:
    raise SystemExit("unknown mode: " + mode)
