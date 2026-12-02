"""Tests for the interlock and the ledger lock. Both fail on the pre-fix code."""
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
