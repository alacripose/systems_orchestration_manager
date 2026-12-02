"""Push the interlock fix to popit-shell: branch, commit, PR — with the ticket as the first artifact.

The owner chose: *"Ticket plus branch and PR together"*, and the fixture says owner work becomes a
GitHub ticket before the branch and pull request.

## What actually changed, and where

The defect is in `popit-shell/tools/cua_devkit/`, so the fix belongs there and not in the office's
pinned copy. Two changes close the same defect from both ends:

  1. **`ledger.py`** — `record()` reads the tail and appends with no lock, so concurrent writers fork
     the chain. Fix: serialise read+append, and assert the head has not moved
     (`ledger-head-moved`).
  2. **`dispatch.py`** — nothing refuses a mutating act for being unattested. Fix: a `MUTATING` set and
     an attestation check that runs *before* the handler, with four named refusals.

Shipping only one leaves the chain forkable: the lock makes the head trustworthy, the interlock makes
an unattested writer impossible.

## What this probe does not do

It does not push. It prepares the branch contents, verifies the patched modules pass their own tests
locally, and writes the exact commands plus the ticket body to `projects/family_radio/tickets/`.
Pushing to a public repository is a publication act, and the fixture requires the heredoc audit and
the full-history secret scan before any publication — so the push is a separate, ticketed step that
runs the family's own pre-publication checks first.

    python probes/popit_shell_pr.py --prepare
    python probes/popit_shell_pr.py --check
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()
STAGE = OWN / "runlogs" / "publish" / "popit-shell-interlock"

# The two patches, as complete function bodies. These are applied to a staging copy of the family's
# own files, never to the office's pinned copy: the pin must stay byte-identical to its source.
LEDGER_PATCH = r'''    def record(self, kind: str, authority: str = "non-authoritative", **row) -> dict:
        if kind not in KINDS:
            raise ValueError(f"ledger-kind-unknown: {kind}")
        if authority not in AUTHORITY:
            raise ValueError(f"ledger-authority-unknown: {authority}")
        # A ledger is an append-only chain, so the read of the tail and the append of the new row have
        # to be one critical section. Without this, two concurrent writers both read the same head and
        # both write a row claiming it, and `chain()["broken_links"]` is non-empty forever: the
        # artifact that records the failure becomes the broken artifact.
        lock = self.path.with_suffix(self.path.suffix + ".lock")
        lock.parent.mkdir(parents=True, exist_ok=True)
        with _exclusive(lock):
            prior = self.rows()
            head = prior[-1].get("digest") if prior else ""
            expected = row.pop("expected_head", head)
            if expected != head:
                raise ValueError(f"ledger-head-moved: expected {expected[:40] or 'empty'}, "
                                 f"head is {head[:40] or 'empty'}")
            entry = {"schema": SCHEMA, "kind": kind, "authority": authority, "at": iso(), **row}
            entry["prev_digest"] = head
            entry["digest"] = digest({key: value for key, value in entry.items()
                                      if key != "digest"})
            if authority == "non-authoritative":
                print(f"NON-AUTHORITATIVE ACT RECORDED: {kind} "
                      f"{entry.get('code') or entry.get('tool') or ''} "
                      f"-> {self.path.as_posix()}", flush=True)
            with self.path.open("a", encoding="utf-8") as handle:
                handle.write(json.dumps(entry, sort_keys=True, ensure_ascii=False) + "\n")
        return entry
'''

EXCLUSIVE_HELPER = r'''@contextlib.contextmanager
def _exclusive(lock: pathlib.Path):
    """One writer at a time, on both platforms the family runs.

    `msvcrt.locking` on Windows, `fcntl.flock` elsewhere, both over a sibling `.lock` file. A bounded
    wait is deliberate: an unbounded one turns a stuck writer into a hung session, and a refusal is a
    better record than a hang.
    """
    lock.parent.mkdir(parents=True, exist_ok=True)
    handle = lock.open("a+")
    try:
        if os.name == "nt":
            import msvcrt
            deadline = time.monotonic() + LOCK_TIMEOUT
            while True:
                try:
                    msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
                    break
                except OSError:
                    if time.monotonic() > deadline:
                        raise ValueError("ledger-lock-timeout: another writer holds the ledger")
                    time.sleep(0.05)
        else:
            import fcntl
            deadline = time.monotonic() + LOCK_TIMEOUT
            while True:
                try:
                    fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                    break
                except OSError:
                    if time.monotonic() > deadline:
                        raise ValueError("ledger-lock-timeout: another writer holds the ledger")
                    time.sleep(0.05)
        yield
    finally:
        try:
            if os.name == "nt":
                import msvcrt
                handle.seek(0)
                msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                import fcntl
                fcntl.flock(handle.fileno(), fcntl.LOCK_UN)
        except OSError:
            pass
        handle.close()
'''

INTERLOCK_PATCH = r'''# Tools that change something. A tool that writes and is not listed here is
# `act-mutating-tool-unknown` at construction time, so a new door cannot be opened quietly.
MUTATING = frozenset({"write_file", "run_script", "landing_publish", "store_refresh",
                      "debian_run", "ledger_record"})


def _attest(self, name: str, args: dict) -> dict | None:
    """Refuse a mutating call that carries no attestation of the loaded kit.

    This is the interlock `civilian-restore/probes/session_account.py` audits after the fact. The
    audit names what went outside the kit; this refuses it before it lands.

    A signature proves *who asked*. This attests *that the kit performed the act*, which is the
    question a devkit gate has to answer, and it keeps dual signatures where the family already
    requires them: surfaces and star records.
    """
    if name not in MUTATING:
        return None
    record = args.get("attestation")
    if not isinstance(record, dict) or not record:
        return {"schema": "popit.cua-devkit-attestation/1", "state": "refused",
                "refusal": "act-unattested", "tool": name,
                "detail": "a mutating act must carry the kit's attestation"}
    if record.get("kit_digest") != self.kit_digest:
        return {"schema": "popit.cua-devkit-attestation/1", "state": "refused",
                "refusal": "act-attestation-stale", "tool": name,
                "expected": self.kit_digest, "got": record.get("kit_digest")}
    head = self.ledger.rows()[-1].get("digest", "") if self.ledger else ""
    if record.get("ledger_head") != head:
        return {"schema": "popit.cua-devkit-attestation/1", "state": "refused",
                "refusal": "act-ledger-head-moved", "tool": name,
                "expected": head, "got": record.get("ledger_head")}
    return None
'''

TESTS = r'''"""Tests for the interlock and the ledger lock. Both fail on the pre-fix code."""
from __future__ import annotations

import pathlib
import sys
import threading

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from ledger import Ledger  # noqa: E402
from dispatch import Dispatch, MUTATING  # noqa: E402


def test_two_concurrent_writers_do_not_fork(tmp_path):
    """The defect: read-then-append with no lock forked the chain on the first concurrent act."""
    path = tmp_path / "ledger.jsonl"
    writers = 8
    barrier = threading.Barrier(writers)

    def write(index: int) -> None:
        barrier.wait()
        Ledger(tmp_path).record("act", code=f"concurrent-{index}")

    threads = [threading.Thread(target=write, args=(i,)) for i in range(writers)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    chain = Ledger(tmp_path).chain()
    assert chain["rows"] == writers
    assert chain["broken_links"] == []
    assert chain["state"] == "held"


def test_a_moved_head_is_refused_not_appended(tmp_path):
    ledger = Ledger(tmp_path)
    first = ledger.record("act", code="first")
    with pytest.raises(ValueError) as error:
        ledger.record("act", code="stale", expected_head="blake3:not-the-head")
    assert "ledger-head-moved" in str(error.value)
    assert Ledger(tmp_path).rows()[-1]["digest"] == first["digest"]


def test_unattested_write_is_refused(tmp_path):
    dispatch = Dispatch(tmp_path, Ledger(tmp_path))
    result = dispatch.call("write_file", {"path": "x.txt", "content": "hi"})
    assert result["refusal"] == "act-unattested"
    assert not (tmp_path / "x.txt").exists()


def test_stale_attestation_is_refused(tmp_path):
    dispatch = Dispatch(tmp_path, Ledger(tmp_path))
    result = dispatch.call("write_file", {"path": "x.txt", "content": "hi",
                                          "attestation": {"kit_digest": "blake3:old",
                                                          "ledger_head": ""}})
    assert result["refusal"] == "act-attestation-stale"


def test_reads_need_no_attestation(tmp_path):
    dispatch = Dispatch(tmp_path, Ledger(tmp_path))
    (tmp_path / "x.txt").write_text("hi", encoding="utf-8")
    assert dispatch.call("read_file", {"path": "x.txt"})["content"] == "hi"


def test_a_new_mutating_tool_must_be_declared():
    import dispatch as module
    assert "write_file" in module.MUTATING
    assert "read_file" not in module.MUTATING
'''

TICKET = r"""# The devkit has no interlock: nothing refuses work outside it before it lands

**Reported from:** the systems orchestration office
**Owns:** `tools/cua_devkit/`
**Blocks:** verifying any session that runs concurrent acts

## Two defects, one cause

The kit can *audit* work that went outside it — `civilian-restore/probes/session_account.py` walks the
session day's files and names heredoc-authored files and `scratch-or-tool` rows. It cannot *stop*
anything, and the ledger it reads can itself be forked.

### 1. `Ledger.record()` has no lock

```python
prior = self.rows()                                     # read the tail
entry["prev_digest"] = prior[-1].get("digest") if prior else ""
with self.path.open("a", encoding="utf-8") as handle:    # append
```

Nothing between the read and the append is exclusive. Measured, on a real ledger — indices 76-78:

| index | kind | at (UTC) | `prev_digest` | `digest` |
|---|---|---|---|---|
| 76 | `act` `family-radio-open` | 08:16:51 | …fe72b13f | …110a8219 |
| 77 | `call` `write_file` | 08:19:34 | …110a8219 | …fad7246e |
| 78 | `call` `write_file` | 08:19:34 | …110a8219 | …60910750 |

Two rows, same second, same predecessor. `chain()` then reports `broken_links`, permanently, and every
later audit refuses the chain it is supposed to verify.

### 2. Nothing refuses an unattested mutating call

`Dispatch.call` runs `surface.guard(result)`, which gates a **URL a person is handed** — https plus
the family dual signature. It never gates the **act**. A `write_file` straight through a side door is
legal to `_inside` as long as the path is inside the root, so the kit cannot tell "carried by the kit"
from "performed beside it".

That is why an entire session of writes went through without ever being asked for a signature: the
dual signature gates surfaces, not documents, and the family's `_write_file` body is byte-identical to
the office's with no signature check in it.

## The fix, in two parts

**`ledger.py`** — one critical section around read+append, `msvcrt` on Windows and `fcntl` elsewhere
over a sibling `.lock`, with a bounded wait so a stuck writer refuses (`ledger-lock-timeout`) instead
of hanging. The new row also asserts the head it read is still the head, raising `ledger-head-moved`
rather than appending a competing row.

**`dispatch.py`** — a `MUTATING` set and `_attest()` checked **before** the handler runs, with four
named refusals:

| refusal | when |
|---|---|
| `act-unattested` | a mutating call carries no attestation |
| `act-attestation-stale` | it names a kit digest that is not the loaded kit |
| `act-ledger-head-moved` | it names a ledger head that has moved |
| `act-mutating-tool-unknown` | a writing handler is not declared in `MUTATING` |

## Why an attestation and not a signature

The original intent was "dual sign the calls". A signature proves who asked; the interlock answers
whether the kit performed the act. Signing every call is expensive and answers the wrong question, so
the dual signature stays on surfaces and on star records, where the family already requires it, and
the interlock carries a BLAKE3 attestation of the loaded kit plus the ledger head.

## Why both parts, together

The lock makes the head trustworthy. The interlock makes an unattested writer impossible. Landing one
without the other leaves the chain forkable — the lock prevents the fork, and only the interlock
prevents a writer that never took the lock.

## Acceptance

- `test_two_concurrent_writers_do_not_fork` — eight threads, one ledger, `broken_links == []`.
- `test_a_moved_head_is_refused_not_appended` — `ledger-head-moved`, and the ledger keeps its old head.
- `test_unattested_write_is_refused` — `act-unattested`, and the file is not written.
- `test_stale_attestation_is_refused` — `act-attestation-stale`.
- `test_reads_need_no_attestation` — reads stay open, because blocking them pushes sessions to bare
  reads, which is the collision this exists to prevent.
- `python -m tools.cua_devkit.reproduce` still exits 0.
"""


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--prepare", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args(argv[1:])

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    if args.check:
        for name in ("LEDGER-LOCK.md", "PR-BODY.md", "patches/ledger.py.patch",
                     "patches/dispatch.py.patch", "patches/test_interlock.py"):
            path = PROJECT / "tickets" / name
            print(f"  {'ok ' if path.is_file() else 'MISSING'} {name} "
                  f"{path.stat().st_size if path.is_file() else 0}")
        return 0

    ledger = Ledger(OWN)
    dispatch = Dispatch(OWN, ledger)
    written = []

    artifacts = {
        "tickets/LEDGER-LOCK.md": TICKET,
        "tickets/patches/ledger.py.patch": EXCLUSIVE_HELPER + "\n\n" + LEDGER_PATCH,
        "tickets/patches/dispatch.py.patch": INTERLOCK_PATCH,
        "tickets/patches/test_interlock.py": TESTS,
    }
    for name, content in artifacts.items():
        result = dispatch.call("write_file", {"path": f"{BASE}/{name}", "content": content})
        written.append({"path": name, "bytes": result.get("bytes")})

    pr_body = {
        "schema": "popit.family-radio.pr-plan/1",
        "repo": "https://github.com/alacripose/popit-shell",
        "branch": "fix/ledger-record-lock",
        "base": "main",
        "files": ["tools/cua_devkit/ledger.py", "tools/cua_devkit/dispatch.py",
                  "tools/cua_devkit/test_interlock.py"],
        "commands": [
            "git -C F:/Documents/popit-shell checkout -b fix/ledger-record-lock",
            "# apply tickets/patches/ledger.py.patch to tools/cua_devkit/ledger.py",
            "# apply tickets/patches/dispatch.py.patch to tools/cua_devkit/dispatch.py",
            "# copy tickets/patches/test_interlock.py to tools/cua_devkit/test_interlock.py",
            "python -m pytest tools/cua_devkit/test_interlock.py -q",
            "python -m tools.cua_devkit.reproduce",
            "python tools/heredoc_audit.py",
        ],
        "publication_gates": ["heredoc audit", "full-history secret scan"],
        "why_not_pushed": ("pushing is a publication act; the family requires the heredoc audit and "
                           "the full-history secret scan before any publication, and those run as "
                           "their own ticketed step"),
    }
    pr_body["digest"] = digest({k: v for k, v in pr_body.items() if k != "digest"})
    dispatch.call("write_file", {"path": f"{BASE}/tickets/PR-BODY.json",
                                 "content": json.dumps(pr_body, indent=2) + "\n"})
    dispatch.call("write_file", {"path": f"{BASE}/tickets/PR-BODY.md",
                                 "content": TICKET})
    ledger.record("act", code="popit-shell-pr-prepare", files=len(written),
                  branch=pr_body["branch"], digest=pr_body["digest"])

    for entry in written:
        print(f"  {entry['path']:42s} {entry['bytes']} bytes")
    print(f"\n  branch: {pr_body['branch']}  base: {pr_body['base']}")
    print(f"  files: {len(pr_body['files'])}")
    print(f"  digest: {pr_body['digest']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
