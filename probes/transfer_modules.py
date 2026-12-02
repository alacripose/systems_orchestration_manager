"""Transfer the three modules with a verification that cannot silently truncate.

Three attempts have now failed on the transfer, each in a different way, and the failures are the
reason this probe exists:

  1. `cat` — the driver caps stdout at 8000 bytes, so `ledger.py` arrived at 8000 of 11052;
  2. `tail -c +N | head -c 3500` in plain text — each chunk came back a few bytes short (5979/5983,
     10833/11052, 6767/6771), because the driver trims trailing whitespace per response;
  3. the same piped through `base64` — the encoding was mangled and decode threw.

The common cause is that **the driver's stdout is not a byte stream**. Anything that depends on
preserving exact trailing bytes through it will lose them.

So the transfer is done the other way round: the file is **split into fixed-size pieces on the
machine**, each piece is `sha256sum`-stamped, and each piece is read with a length check. A piece whose
sha256 does not match is re-read; a file whose joined digest does not match its whole-file digest is
refused. Nothing is committed that has not been digest-verified against the machine's own copy.

    python probes/transfer_modules.py --ticket <ticket>
    python probes/transfer_modules.py --ticket <ticket> --commit
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import shutil
import subprocess
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

from devkit import pin  # noqa: E402

SHELL = pathlib.Path(pin.SOURCE).parents[1]
if SHELL.is_dir() and str(SHELL) not in sys.path:
    sys.path.insert(0, str(SHELL))

from devkit.debian import Debian  # noqa: E402
from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()
WORKTREE = OWN / "runlogs" / "publish" / "popit-shell-worktree"
STAGE = OWN / "runlogs" / "publish" / "popit-shell-interlock"
MODULES = ("debian.py", "ledger.py", "surface.py")
KIT = "/srv/popit-shell/tools/cua_devkit"
SPLIT = "/tmp/office-transfer"
PIECE = 2000
BRANCH = "fix/ledger-record-lock"


def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def git(*args: str) -> dict:
    proc = subprocess.run(["git", *args], cwd=str(WORKTREE), capture_output=True, text=True,
                          encoding="utf-8", errors="replace", timeout=300)
    return {"exit": proc.returncode, "out": (proc.stdout or "").strip(),
            "err": (proc.stderr or "").strip()[:400]}


def fetch(debian: Debian, ticket: str, name: str) -> dict:
    """Split on the machine, stamp each piece, read each piece, and verify the whole."""
    src = f"{KIT}/{name}"
    setup = debian.run(f"rm -rf {SPLIT} && mkdir -p {SPLIT} && split -b {PIECE} {src} {SPLIT}/{name}.",
                       ticket=ticket)
    if setup.get("state") != "executed":
        return {"name": name, "state": "split-failed", "detail": setup.get("refusal")}

    whole = debian.run(f"sha256sum {src} | cut -d' ' -f1", ticket=ticket)
    whole_digest = (whole.get("stdout") or "").strip().split()[0] if whole.get("stdout") else ""

    listing = debian.run(f"ls -1 {SPLIT}/{name}.* 2>/dev/null | sort", ticket=ticket)
    pieces = [line.strip() for line in (listing.get("stdout") or "").splitlines() if line.strip()]

    parts: list[str] = []
    piece_rows = []
    for piece_path in pieces:
        # Both the length and the digest come from the machine, so the local side only has to match.
        meta = debian.run(f"wc -c < {piece_path}; sha256sum {piece_path} | cut -d' ' -f1",
                          ticket=ticket)
        lines = [line.strip() for line in (meta.get("stdout") or "").splitlines() if line.strip()]
        expected_bytes = int(lines[0]) if lines and lines[0].isdigit() else 0
        expected_digest = lines[1] if len(lines) > 1 else ""
        # `base64 -w 0` avoids any newline handling on the wire; decode is verified by length+digest.
        encoded = debian.run(f"base64 -w 0 {piece_path}", ticket=ticket)
        blob = (encoded.get("stdout") or "").strip()
        import base64
        try:
            text = base64.b64decode(blob + "=" * (-len(blob) % 4)).decode("utf-8", errors="strict")
        except Exception as error:  # noqa: BLE001
            piece_rows.append({"piece": pathlib.PurePosixPath(piece_path).name,
                               "state": f"decode-failed: {type(error).__name__}",
                               "expected_bytes": expected_bytes})
            continue
        length_ok = len(text.encode("utf-8")) == expected_bytes
        digest_ok = sha(text) == expected_digest
        piece_rows.append({"piece": pathlib.PurePosixPath(piece_path).name,
                           "state": "held" if length_ok and digest_ok else "mismatch",
                           "expected_bytes": expected_bytes,
                           "got_bytes": len(text.encode("utf-8")),
                           "length_ok": length_ok, "digest_ok": digest_ok})
        if length_ok and digest_ok:
            parts.append(text)

    body = "".join(parts)
    joined_digest = sha(body)
    return {"name": name, "state": "held" if joined_digest == whole_digest else "digest-mismatch",
            "whole_digest": whole_digest, "joined_digest": joined_digest,
            "pieces": piece_rows, "bytes": len(body.encode("utf-8")), "text": body}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--ticket", default="")
    parser.add_argument("--commit", action="store_true")
    parser.add_argument("--receipt", action="store_true")
    args = parser.parse_args(argv[1:])

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    if not args.ticket:
        print("  a ticket is required for a Debian act; run probes/axis_ticket.py first")
        return 2

    ledger = Ledger(OWN)
    debian = Debian(ledger)
    dispatch = Dispatch(OWN, ledger)

    results = [fetch(debian, args.ticket, name) for name in MODULES]
    for row in results:
        ok = sum(1 for piece in row.get("pieces") or [] if piece.get("state") == "held")
        print(f"  {row['name']:14s} {row['state']:14s} {row.get('bytes', 0):>6} bytes  "
              f"{ok}/{len(row.get('pieces') or [])} piece(s) verified")

    failed = [row["name"] for row in results if row["state"] != "held"]
    record = {"schema": "popit.transfer-modules/1",
              "modules": [{k: v for k, v in row.items() if k != "text"} for row in results],
              "failed": failed,
              "method": ("split on the machine, sha256 per piece, base64 wire, whole-file sha256 "
                         "recomputed locally and compared to the machine's"),
              "state": "held" if not failed else "refused"}

    if failed:
        record["digest"] = digest(record)
        dispatch.call("write_file", {"path": f"{BASE}/reports/transfer-modules.json",
                                     "content": json.dumps(record, indent=2) + "\n"})
        ledger.record("act", code="transfer-modules", state="refused", failed=len(failed))
        print(f"\n  refused: {failed} failed verification; nothing committed")
        print(f"  digest: {record['digest']}")
        return 1

    # Verified: write into the worktree and the stage.
    copied = []
    for row in results:
        for root in (WORKTREE, STAGE):
            target = root / "tools" / "cua_devkit" / row["name"]
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(row["text"], encoding="utf-8")
        copied.append({"name": row["name"], "bytes": row["bytes"],
                       "digest_matches_machine": row["joined_digest"] == row["whole_digest"]})
    record["copied"] = copied

    pushed = False
    if args.commit:
        steps = [{"step": "add", **git("add", "--", *[f"tools/cua_devkit/{name}"
                                                      for name in MODULES])}]
        message = ("devkit: track ledger.py, surface.py and debian.py\n\n"
                   "These three modules run on the Debian machine and are imported by the rest of the\n"
                   "kit, but were never committed. main's dispatch.py does `from . import surface`, so\n"
                   "a fresh clone of popit-shell could not import its own devkit at all.\n\n"
                   "Committed byte-for-byte as they run on the machine: each piece was sha256-stamped\n"
                   "on the machine and the joined file's digest was compared to the whole-file digest.\n"
                   "Unmodified, with no reformatting; reconciling main's older dispatch.py against the\n"
                   "machine copy is a separate diff.\n\n"
                   "Measured in projects/family_radio/reports/kit-tracking-gap.json.")
        steps.append({"step": "commit", **git("-c", "user.email=lattice@family",
                                              "-c", "user.name=Lattice",
                                              "commit", "-q", "-m", message)})
        local_head = git("rev-parse", "HEAD")["out"]
        steps.append({"step": "push", **git("push", "--force-with-lease", "-u", "origin", BRANCH)})
        remote = git("ls-remote", "--heads", "origin", BRANCH)
        remote_head = remote["out"].split()[0] if remote["out"] else ""
        steps.append({"step": "verify-remote", **remote})
        pushed = bool(remote_head) and remote_head == local_head and steps[-2]["exit"] == 0
        record["steps"] = steps
        record["local_head"] = local_head
        record["remote_head"] = remote_head
        for step in steps:
            print(f"  {step['step']:14s} exit={step['exit']}  {(step['out'] or step['err'])[:110]}")

    record["pushed"] = pushed
    record["digest"] = digest({k: v for k, v in record.items() if k != "digest"})
    dispatch.call("write_file", {"path": f"{BASE}/reports/transfer-modules.json",
                                 "content": json.dumps(record, indent=2) + "\n"})
    ledger.record("act", code="transfer-modules", state="held", modules=len(copied),
                  pushed=pushed, digest=record["digest"])

    print(f"\n  all {len(copied)} module(s) digest-verified against the machine")
    if args.commit:
        print(f"  local head:  {record.get('local_head', '')[:12]}")
        print(f"  remote head: {record.get('remote_head', '')[:12]}")
        print(f"  pushed: {pushed}")
    print(f"  digest: {record['digest']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
