"""Put the ticket and the audit report through the pinned devkit door.

The Rust door's `prove-write` blocked before it wrote a byte: two runs, 120 s and 40 s, no file,
no output, exit 124. This runner uses the office's pinned `devkit.dispatch.Dispatch`, which is the
door `docs/devkit-scope.md` names, so every write is still one act with a receipt and a ledger row.

It prints one JSON line per act: target, sha256 before, sha256 after, bytes and the door's answer.
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import sys

ROOT = pathlib.Path("F:/Documents/systems_orchestration_manager")
sys.path.insert(0, str(ROOT))

from devkit.dispatch import Dispatch  # noqa: E402

JOBS = [
    ("tickets/FIXTURE-0006.md", "probes/FIXTURE-0006.draft.md"),
    ("docs/audits/2026-12-11-register-loss.md", "probes/2026-12-11-register-loss.draft.md"),
]


def digest(path: pathlib.Path) -> str:
    if not path.exists():
        return "absent"
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    door = Dispatch(ROOT)
    for target, source in JOBS:
        path = ROOT / target
        before = digest(path)
        text = (ROOT / source).read_text(encoding="utf-8")
        answer = door.call("write_file", {"path": target, "content": text})
        print(json.dumps({"target": target, "source": source, "before": before,
                          "after": digest(path), "bytes": answer.get("bytes"),
                          "door": answer.get("path")}, sort_keys=True))

    row = door.call("ledger_record", {
        "kind": "collision",
        "code": "fixture-header-injected",
        "detail": ("commit e6f8b5be20f2121749a49a32cbef704ead4608fe edited the office fixture block "
                   "on 2026-12-08: it deleted the system-message example at old lines 12 and 13, the "
                   "honeypot example at old lines 29 to 37, and replaced the Work surface paragraph at "
                   "line 4 with lines 4 to 6, two of them upper case. The 2026-12-11 rollout then copied "
                   "that thin block into 56 registers, and 40 of them lost 411 owner lines. No harness "
                   "bundle carries the inserted text."),
        "instruction": ("The fixture block is owner canon. A commit that changes it names every line it "
                        "removes, and a rollout copies the registered block without trimming a line. A "
                        "restore restores from HEAD, never from an index that holds the write."),
        "owner_verbatim": "Did the missing lines get readded back to the permanent fixtures that it wrongly assumed didn't belong",
    })
    print(json.dumps({"ledger": row.get("digest") or row, "authority": "non-authoritative"}, sort_keys=True, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
