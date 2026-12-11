"""Rebuild the three Debian registers from quoted sources, over the carrier that works.

Sources, in this order, and nothing else:

  1. The fixture block, lines 1 to 80, from the surviving byte copy
     `projects/prose-audit/debian-fixture/debian-popit-shell.md` (175 lines, 27,582 bytes,
     sha256 b36c702b…), except part D, which is the owner's line from the owner note.
  2. The audit block, from the same copy. It is generated from the canonical record and is the
     same text in all three registers, which each reported 217 findings.
  3. The heading line, from that register's own four-line stub, which the writer had already
     changed from an em dash to a comma so the gate accepts it.

The header digest is recomputed by the family's own rule: BLAKE3 over the block from the begin
marker to the end marker, with the Header digest line replaced by `**Header digest:**`. Applied
to the untouched copy that rule gives `blake3:c607201f…`, the value the family recorded at 04:08,
so the rule is checked against an independent measurement. The register digest is recomputed with
the pinned gate's own rule, exactly as `projects/prose-audit/register_writer.py` applies it.

Before a write, the stub on the machine is copied to `<path>.stub-20261211T111730`, so the damaged
state stays as evidence there too. After a write, the sha256 is read back from the machine.
"""
from __future__ import annotations

import hashlib
import importlib.util
import pathlib
import re
import shlex
import subprocess
import sys

ROOT = pathlib.Path("F:/Documents/systems_orchestration_manager")
sys.path.insert(0, str(ROOT))
sys.path.insert(0, "F:/Documents/popit-shell")

from devkit.dispatch import Dispatch  # noqa: E402
import debian_view  # noqa: E402

GATE = pathlib.Path("F:/Documents/prose-fundamentals/tools/family_prose_gate.py")
spec = importlib.util.spec_from_file_location("family_prose_gate", GATE)
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)

COPY = ROOT / "projects" / "prose-audit" / "debian-fixture" / "debian-popit-shell.md"
WORK = ROOT / "projects" / "debian-register-restore"
NOTE = ROOT / "docs" / "audits" / "2026-12-11-block-owner-source.md"
STUBS = ROOT / "evidence" / "debian-registers"
FILES = [
    ("debian-popit-shell", "/home/alacrity/civilian-restore/AGENTS.md", "civilian-restore"),
    ("debian-cua-devkit", "/home/alacrity/cua-devkit/AGENTS.md", "cua-devkit"),
    ("debian-popit-driver", "/home/alacrity/popit-driver/AGENTS.md", "popit-driver"),
]
DIGEST_LINE = re.compile(r"^\*\*Header digest:\*\* `blake3:([0-9a-f]{64})`\s*$", re.M)
STUB_TAG = "stub-20261211T111730"


def sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def family_header_digest(block: str) -> tuple[str, str]:
    stated = DIGEST_LINE.search(block)
    payload = DIGEST_LINE.sub("**Header digest:**", block)
    import blake3

    computed = "blake3:" + blake3.blake3(payload.encode("utf-8")).hexdigest()
    return ("blake3:" + stated.group(1)) if stated else "none", computed


def owner_line(marker: str) -> str:
    inside = False
    for line in NOTE.read_text(encoding="utf-8").split("\n"):
        if line.startswith("```"):
            inside = not inside
            continue
        if inside and marker in line:
            return line
    raise SystemExit("owner-line-absent: " + marker)


def build(stub: pathlib.Path) -> tuple[str, dict]:
    copy_lines = COPY.read_text(encoding="utf-8").split("\n")
    block_start = next(i for i, line in enumerate(copy_lines) if "family-permanent-fixture:begin" in line)
    block_end = next(i for i, line in enumerate(copy_lines) if "family-permanent-fixture:end" in line)
    heading_at = next(i for i, line in enumerate(copy_lines) if line.startswith("# ") and "family project authority" in line)
    block = copy_lines[block_start:block_end + 1]
    tail = copy_lines[heading_at + 1:]
    heading = next(line for line in stub.read_text(encoding="utf-8").split("\n")
                   if line.startswith("# ") and "family project authority" in line)

    stated, copy_recomputed = family_header_digest("\n".join(block))
    part_d = owner_line("**Debian-side locations (3):**")
    for index, line in enumerate(block):
        if "**Debian-side locations (3):**" in line:
            block[index] = part_d
    _, after_recomputed = family_header_digest("\n".join(block))
    for index, line in enumerate(block):
        if DIGEST_LINE.match(line):
            block[index] = f"**Header digest:** `{after_recomputed}`"

    body = "\n".join(block + [""] + [heading] + tail).rstrip("\n") + "\n"
    placeholder = "**Register digest:** `blake3:" + "0" * 64 + "`"
    candidate = body + "\n" + placeholder + "\n"
    payload = gate.REGISTER_DIGEST_LINE.sub(gate.REGISTER_PLACEHOLDER, candidate)
    import blake3

    register_digest = "blake3:" + blake3.blake3(payload.encode("utf-8")).hexdigest()
    final = gate.REGISTER_DIGEST_LINE.sub("**Register digest:** `" + register_digest + "`", candidate, count=1)
    detail = {"heading": heading, "stated": stated, "copy_recomputed": copy_recomputed,
              "owner_row_recomputed": after_recomputed, "register_digest": register_digest,
              "lines": len(final.splitlines()), "bytes": len(final.encode("utf-8")),
              "parts": {"A": owner_line("**Work surface:**") in final,
                        "B": owner_line("An example of a system message is here:") in final,
                        "C": owner_line('This is an example of "Honeypot behavior"') in final,
                        "D": part_d in final,
                        "E": after_recomputed in final}}
    return final, detail


def ssh(remote: str) -> subprocess.CompletedProcess:
    return debian_view._ssh(remote, binary=False)


def scp(local: pathlib.Path, remote: str) -> subprocess.CompletedProcess:
    wsl_path = "/mnt/f/" + local.as_posix().split("F:/", 1)[1]
    command = (f"cd /root; /usr/bin/scp -o BatchMode=yes -o ConnectTimeout=5 "
               f"-i {shlex.quote(debian_view.KEY)} {shlex.quote(wsl_path)} "
               f"{shlex.quote('root@' + debian_view.HOST + ':' + remote)}")
    return subprocess.run(["wsl.exe", "-d", debian_view.DISTRO, "-u", "root", "--", "sh", "-c", command],
                          capture_output=True, text=True, **debian_view.WINDOWLESS)


def main() -> int:
    door = Dispatch(ROOT)
    WORK.mkdir(parents=True, exist_ok=True)
    built = {}
    for name, remote, short in FILES:
        text, detail = build(STUBS / f"{short}.AGENTS.md")
        target = WORK / f"{name}.md"
        target.write_text(text, encoding="utf-8", newline="\n")
        built[name] = (remote, target, detail)
        print(f"{name}: {detail['heading']}")
        print(f"  stated {detail['stated']} copy-recomputed {detail['copy_recomputed']}")
        print(f"  owner-row-recomputed {detail['owner_row_recomputed']} register {detail['register_digest']}")
        print(f"  lines {detail['lines']} bytes {detail['bytes']} parts {detail['parts']}")
        print(f"  local sha256 {sha_bytes(target.read_bytes())}")
    if "--dry" in sys.argv:
        print("dry run: nothing written to the machine")
        return 0

    frames = ["project\tremote\tstub_backup\tlocal_sha256\tremote_sha256\tmatch\tlines\tbytes\tA\tB\tC\tD\tE\tregister_digest"]
    for name, (remote, target, detail) in built.items():
        backup = f"{remote}.{STUB_TAG}"
        kept = ssh(f"test -f {shlex.quote(backup)} || cp {shlex.quote(remote)} {shlex.quote(backup)}; ls -l {shlex.quote(backup)}")
        put = scp(target, remote)
        if put.returncode != 0:
            print(f"{name}: scp refused {(put.stderr or put.stdout).strip()[:160]}")
            continue
        own = ssh(f"chown alacrity:alacrity {shlex.quote(remote)}; sha256sum {shlex.quote(remote)}; wc -lc {shlex.quote(remote)}; stat -c %y {shlex.quote(remote)}")
        out = (own.stdout or "").splitlines()
        remote_sha = out[0].split()[0] if out else "none"
        counts = out[1].split() if len(out) > 1 else ["0", "0"]
        local_sha = sha_bytes(target.read_bytes())
        frames.append("\t".join([name, remote, backup, local_sha, remote_sha,
                                 "yes" if remote_sha == local_sha else "no", counts[0], counts[1],
                                 *["present" if detail["parts"][key] else "absent" for key in "ABCDE"],
                                 detail["register_digest"]]))
        print(f"{name}: backup {kept.stdout.strip()[:60]} remote sha {remote_sha[:16]} match={remote_sha == local_sha} lines {counts[0]} bytes {counts[1]}")

    payload = "\n".join(frames) + "\n"
    answer = door.call("write_file", {"path": "evidence/debian-registers/restored-frames.tsv", "content": payload})
    print(f"restored-frames.tsv {answer.get('bytes')} bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
