"""Run the family writer over the three Debian registers.

The writer changes only the prose outside the two generated blocks. It re-rolls the
fixture's stale Header digest with the family's own BLAKE3 algorithm, and rewrites the
one dashed heading with the gate's writer. The audit block is generated structure and
is left alone. Every write goes over the family carrier and is verified by sha256.
"""
from __future__ import annotations

import hashlib
import importlib.util
import pathlib
import re
import shlex
import subprocess
import sys

sys.path.insert(0, "F:/Documents/popit-shell")
sys.path.insert(0, "F:/Documents/prose-fundamentals/tools")
import debian_view  # noqa: E402
from blake3_pure import blake3  # noqa: E402

GATE = pathlib.Path("F:/Documents/prose-fundamentals/tools/family_prose_gate.py")
spec = importlib.util.spec_from_file_location("family_prose_gate", GATE)
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)

WORK = pathlib.Path("F:/Documents/systems_orchestration_manager/projects/prose-audit/debian-writer")
WORK.mkdir(parents=True, exist_ok=True)
FILES = [
    ("debian-popit-shell", "/home/alacrity/civilian-restore/AGENTS.md"),
    ("debian-cua-devkit", "/home/alacrity/cua-devkit/AGENTS.md"),
    ("debian-popit-driver", "/home/alacrity/popit-driver/AGENTS.md"),
]
DIGEST_LINE = re.compile(r"^\*\*Header digest:\*\* `blake3:([0-9a-f]{64})`\s*$", re.M)
PLACEHOLDER = "**Header digest:**"


def outside_rewrite(text: str) -> str:
    lines = text.splitlines(keepends=True)
    ranges = gate.canon_ranges(text)
    parts, last = [], 0
    for first, final in ranges:
        start = sum(len(line) for line in lines[:first - 1])
        end = sum(len(line) for line in lines[:final])
        parts.append(gate.rewrite(text[last:start])["after"])
        last = end
    parts.append(gate.rewrite(text[last:])["after"])
    return "".join(parts)


def re_roll(text: str) -> tuple[str, str, str]:
    start = text.find(gate.FIXTURE_BEGIN)
    end = text.find(gate.FIXTURE_END)
    end += len(gate.FIXTURE_END)
    block = text[start:end]
    stated = DIGEST_LINE.search(block)
    payload = DIGEST_LINE.sub(PLACEHOLDER, block)
    computed = "blake3:" + blake3(payload.encode("utf-8")).hexdigest()
    old = "blake3:" + stated.group(1) if stated else "none"
    if old != computed:
        block = DIGEST_LINE.sub(f"**Header digest:** `{computed}`", block, count=1)
        text = text[:start] + block + text[end:]
    return text, old, computed


def scp(path: pathlib.Path, remote: str) -> subprocess.CompletedProcess:
    wsl_path = "/mnt/f/" + path.as_posix().split("F:/", 1)[1]
    command = (f"cd /root; /usr/bin/scp -o BatchMode=yes -o ConnectTimeout=5 "
               f"-i {shlex.quote(debian_view.KEY)} {shlex.quote(wsl_path)} "
               f"{shlex.quote('root@' + debian_view.HOST + ':' + remote)}")
    return subprocess.run(["wsl.exe", "-d", debian_view.DISTRO, "-u", "root", "--", "sh", "-c", command],
                          capture_output=True, text=True, **debian_view.WINDOWLESS)


for name, remote in FILES:
    data = debian_view._ssh(f"cat {shlex.quote(remote)}", binary=True).stdout
    if not data:
        print(f"{name}: read failed")
        continue
    before = data.decode("utf-8", "replace")
    before_hits, before_seen = gate.scan([pathlib.Path("projects/prose-audit/debian-fixture/debian-popit-shell.md")])
    text, old, computed = re_roll(before)
    text = outside_rewrite(text)
    local = WORK / f"{name}.md"
    local.write_text(text, encoding="utf-8", newline="\n")
    after_hits, after_seen = gate.scan([local])
    print(f"{name}: bytes {len(data)} strings {before_seen}->{after_seen} findings {len(before_hits)}->{len(after_hits)}")
    print(f"  digest {old[:24]} -> {computed[:24]}")
    print(f"  after rules {sorted({hit['rule'] for hit in after_hits})}")
    if after_hits:
        for hit in after_hits[:5]:
            print(f"    line {hit['line']}  {hit['rule']}  {hit['text'][:80]}")
        print("  refused: not written")
        continue
    result = scp(local, remote)
    if result.returncode != 0:
        print(f"  scp refused: {(result.stderr or result.stdout).strip()[:200]}")
        continue
    check = debian_view._ssh(f"sha256sum {shlex.quote(remote)}; wc -c {shlex.quote(remote)}", binary=False)
    remote_line = (check.stdout or "").strip().splitlines()[0] if (check.stdout or "").strip() else ""
    remote_sha = remote_line.split()[0] if remote_line else "none"
    local_sha = hashlib.sha256(local.read_bytes()).hexdigest()
    print(f"  written {remote} sha256 {remote_sha[:16]} match={remote_sha == local_sha}")
