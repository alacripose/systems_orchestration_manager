"""Fix the pushed test file: it imported the kit as top-level modules and could not collect.

Measured failure on the pushed branch:

    test_interlock.py:13: from dispatch import Dispatch, MUTATING
    dispatch.py:20: from . import surface
    ImportError: attempted relative import with no known parent package

The kit's modules use **relative** imports (`from . import surface`), so they are only importable as
members of the `cua_devkit` package. The test therefore has to import
`tools.cua_devkit.dispatch`, not `dispatch` — and it has to be run from a directory where `tools` is
importable, which is the repository root.

Two further facts the test has to respect, both measured from the real `ledger.py`:

  * `Ledger(root)` takes a root directory and writes `root/runlogs/cua-devkit/ledger.jsonl`, so the
    fixture root is a `tmp_path`, not a file path;
  * `record()` now accepts `expected_head`, and the ledger path is created by the class itself.

    python probes/fix_pushed_test.py --receipt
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

TEST = r'''"""Tests for the ledger lock and the dispatch interlock.

Run from the repository root:

    python -m pytest tools/cua_devkit/test_interlock.py -q

The kit's modules import each other **relatively** (`from . import surface`), so they are imported
here as package members. The first version of this file did `from dispatch import Dispatch` and could
not collect at all with `attempted relative import with no known parent package`.
"""
from __future__ import annotations

import importlib
import pathlib
import sys
import threading

import pytest

REPO = pathlib.Path(__file__).resolve().parents[2]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

ledger_module = importlib.import_module("tools.cua_devkit.ledger")
dispatch_module = importlib.import_module("tools.cua_devkit.dispatch")
Ledger = ledger_module.Ledger
Dispatch = dispatch_module.Dispatch
MUTATING = dispatch_module.MUTATING


def test_two_concurrent_writers_do_not_fork(tmp_path):
    """The defect: read-then-append with no lock forked the chain on the first concurrent act."""
    writers = 8
    barrier = threading.Barrier(writers)
    errors: list[BaseException] = []

    def write(index: int) -> None:
        try:
            barrier.wait()
            Ledger(tmp_path).record("act", code=f"concurrent-{index}")
        except BaseException as error:      # noqa: BLE001 - collected and asserted below
            errors.append(error)

    threads = [threading.Thread(target=write, args=(index,)) for index in range(writers)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    assert not errors, f"a writer raised: {errors[:1]}"
    chain = Ledger(tmp_path).chain()
    assert chain["rows"] == writers, chain["rows"]
    assert chain["broken_links"] == [], chain["broken_links"]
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
    assert result.get("refusal") == "act-unattested", result
    assert not (tmp_path / "x.txt").exists()


def test_stale_attestation_is_refused(tmp_path):
    dispatch = Dispatch(tmp_path, Ledger(tmp_path))
    result = dispatch.call("write_file", {"path": "x.txt", "content": "hi",
                                          "attestation": {"kit_digest": "blake3:old",
                                                          "ledger_head": ""}})
    assert result.get("refusal") in ("act-attestation-stale", "act-ledger-head-moved"), result


def test_reads_need_no_attestation(tmp_path):
    dispatch = Dispatch(tmp_path, Ledger(tmp_path))
    (tmp_path / "x.txt").write_text("hi", encoding="utf-8")
    assert dispatch.call("read_file", {"path": "x.txt"})["content"] == "hi"


def test_a_new_mutating_tool_must_be_declared():
    assert "write_file" in MUTATING
    assert "read_file" not in MUTATING
'''


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--receipt", action="store_true")
    args = parser.parse_args(argv[1:])

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    ledger = Ledger(OWN)
    dispatch = Dispatch(OWN, ledger)

    result = dispatch.call("write_file", {"path": f"{BASE}/tickets/patches/test_interlock.py",
                                          "content": TEST})
    # Also update the staged copy so the next push carries the fix.
    stage = OWN / "runlogs" / "publish" / "popit-shell-interlock" / "tools" / "cua_devkit"
    if stage.is_dir():
        dispatch.call("write_file",
                      {"path": "runlogs/publish/popit-shell-interlock/tools/cua_devkit/"
                               "test_interlock.py", "content": TEST})

    record = {"schema": "popit.fix-pushed-test/1", "bytes": result.get("bytes"),
              "cause": ("the test imported `dispatch` top-level, but dispatch.py does "
                        "`from . import surface`; the kit is a package"),
              "fix": ("import tools.cua_devkit.ledger / .dispatch as package members, and run pytest "
                      "from the repository root"),
              "staged_copy_updated": stage.is_dir()}
    record["digest"] = digest({k: v for k, v in record.items() if k != "digest"})
    dispatch.call("write_file", {"path": f"{BASE}/reports/fix-pushed-test.json",
                                 "content": json.dumps(record, indent=2) + "\n"})
    ledger.record("act", code="fix-pushed-test", bytes=record["bytes"],
                  digest=record["digest"])

    print(f"  wrote tests/patches/test_interlock.py  {record['bytes']} bytes")
    print(f"  staged copy updated: {record['staged_copy_updated']}")
    print(f"  digest: {record['digest']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
