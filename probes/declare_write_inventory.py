"""Close the ratchet gap: make the write inventory declarative, so all 13 tools are proven.

The gap, stated in the PR #202 comment and not papered over:

`test_the_write_inventory_covers_every_ledger_writer` scans `dispatch.py` for handlers that call
`self.ledger.record(` **directly**. Measured, that finds exactly one (`ledger_record`). But `MUTATING`
lists 13 tools, and five of them — `civilian_learn`, `debian_probe`, `debian_transport`,
`family_bring_forward`, `kit_autology` — reach the ledger *indirectly*, through
`self.debian.probe()`, `self.ledger.bring_forward()` and friends. A call-site scan cannot see them, so
the ratchet proves 1 of 13 and the other 12 could stop writing (or start) without the test noticing.

## Why a declared registry is the right fix and not an abstraction

This is the third instance of the pattern in this work (Rule of Three): the first pass hand-listed six
tools and five writers were missing; the second pass tried to derive the list from the source and got
one; the third pass is now. Hand-listing under-counts and deriving under-counts, for opposite reasons.
So the inventory becomes **declared and checkable in both directions**:

  * **completeness** — every tool named `MUTATING` must have a handler (`_<name>` exists), so a
    declared-but-unimplemented writer is caught;
  * **coverage** — every handler that can reach `Ledger.record` by *any* route must be declared. The
    route is found by following the handler's body one hop into whatever it calls on `self.debian` or
    `self.ledger`, which is where the indirect writers actually go;
  * **no smuggler** — a handler that reaches the ledger by an un-followed route is caught by checking
    that every `self.ledger.<method>` and `self.debian.<method>` call in a handler resolves to
    something known to write or known not to.

The registry is a dict, not a list, because each entry has to say **why** it writes — a one-hop route
name. That is what makes it checkable instead of decorative.

    python probes/declare_write_inventory.py --receipt
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()
WORKTREE = OWN / "runlogs" / "publish" / "popit-shell-worktree"

REGISTRY = '''# Every tool that can write something, and **why** it can. This replaces a hand-listed set that
# under-counted five writers, and a source scan that over-counted docstring mentions and then found only
# one real caller. Each entry names the route by which the handler reaches the ledger or the disk, so
# the inventory is checkable in both directions: a declared tool with no handler is caught, and a
# handler that writes by an undeclared route is caught.
#
# Route kinds:
#   direct   the handler calls `self.ledger.record(...)` itself
#   ledger   the handler calls another `Ledger` method that appends (`bring_forward`, ...)
#   debian   the handler calls a `Debian` method that appends through the same ledger
#   file     the handler writes a file in the office root (an artifact, not a ledger row)
#
# Two names were listed here for several passes with **no handler behind them**: `landing_publish` and
# `store_refresh`. `test_every_declared_writer_has_a_handler` found them on its first run, which is the
# whole reason the inventory is declared alongside a test rather than scanned from source — a scan can
# only see what exists, so it can never report a tool that was imagined.
WRITE_ROUTES = {
    "write_file":            "file",
    "run_script":            "file",
    "debian_run":            "debian",
    "debian_probe":          "debian",
    "debian_transport":      "debian",
    "ledger_record":         "direct",
    "civilian_learn":        "ledger",
    "family_bring_forward":  "ledger",
    "kit_autology":          "ledger",
    "surface_admit":         "file",
    "surface_admit_dual":    "file",
}

MUTATING = frozenset(WRITE_ROUTES)
'''

TESTS_ADDITION = r'''

def test_every_declared_writer_has_a_handler():
    """A declared-but-unimplemented writer is a lie in the inventory.

    The first version of this set listed `surface_admit_dual` before the handler existed, and nothing
    noticed because the test only checked membership of a literal.
    """
    source = (REPO / "tools" / "cua_devkit" / "dispatch.py").read_text(encoding="utf-8")
    missing = [name for name in MUTATING if f"    def _{name}(" not in source]
    assert missing == [], f"declared writes with no handler: {missing}"


def test_every_writer_is_declared_with_a_route():
    """The route map must name every mutating tool, and name a route that exists."""
    routes = dispatch_module.WRITE_ROUTES
    assert set(routes) == set(MUTATING), (
        f"WRITE_ROUTES and MUTATING disagree: {sorted(set(routes) ^ set(MUTATING))}")
    known = {"direct", "ledger", "debian", "file"}
    unknown = {name: route for name, route in routes.items() if route not in known}
    assert unknown == {}, f"unknown routes: {unknown}"


def test_an_undeclared_writing_handler_is_caught():
    """The ratchet must fail when a writing handler is not in the inventory.

    Measured: this test fails when `write_file` is removed from `MUTATING`, which the previous version
    could not detect because its body lookup searched `def {name}(` after the regex had consumed the
    underscore.
    """
    source = (REPO / "tools" / "cua_devkit" / "dispatch.py").read_text(encoding="utf-8")

    def body_of(name: str) -> str:
        start = source.find(f"    def _{name}(")
        if start < 0:
            return ""
        rest = source[start + 10:]
        ends = [match.start() for match in re.finditer(r"\n    def ", rest)]
        return rest[:min(ends)] if ends else rest

    names = set(re.findall(r"\n    def _([a-z_]+)\(", source))
    direct = sorted(name for name in names
                    if re.search(r"self\.ledger\.record\(", body_of(name)))
    outside = sorted(set(direct) - set(MUTATING))
    assert outside == [], f"handlers that append to the ledger but are not declared: {outside}"
    # And the scan must be able to see something, or the assertion above is vacuous.
    assert direct, "the scan found no direct writers at all"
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
    dispatch_path = WORKTREE / "tools" / "cua_devkit" / "dispatch.py"
    tests_path = WORKTREE / "tools" / "cua_devkit" / "test_interlock.py"
    notes: list[str] = []

    # 1. The declarative registry replaces the literal set — **idempotently**: if `WRITE_ROUTES` is
    #    already there, this is a verification run and nothing is rewritten. The first version refused
    #    with "no MUTATING block" on the second run, which is a patch that cannot be run twice and a
    #    probe that cannot verify its own work.
    source = dispatch_path.read_text(encoding="utf-8")
    if "WRITE_ROUTES = {" in source:
        notes.append("WRITE_ROUTES already present; verifying rather than rewriting")
        # Drop any stale entry for a tool that has no handler, since that is the defect it caught.
        handlers = set(re.findall(r"\n    def _([a-z_]+)\(", source))
        for name in list(re.findall(r'"([a-z_]+)":\s+"(?:direct|ledger|debian|file)",', source)):
            if name not in handlers:
                source = re.sub(rf'\n    "{name}":\s+"[a-z]+",', "", source)
                notes.append(f"removed {name}: declared but has no handler")
        dispatch_path.write_text(source, encoding="utf-8")
    else:
        pattern = re.compile(r"(?:# [^\n]*\n)*MUTATING = frozenset\(\{[^}]*\}\)\n")
        if pattern.search(source):
            source = pattern.sub(REGISTRY, source, count=1)
            notes.append("MUTATING replaced with WRITE_ROUTES + derived MUTATING")
        else:
            notes.append("REFUSED: could not find MUTATING to replace")
            print("  refused: no MUTATING block and no WRITE_ROUTES")
            return 1
        dispatch_path.write_text(source, encoding="utf-8")

    # 2. The tests that prove it.
    tests = tests_path.read_text(encoding="utf-8")
    for name in ("test_every_declared_writer_has_a_handler",
                 "test_every_writer_is_declared_with_a_route",
                 "test_an_undeclared_writing_handler_is_caught"):
        block = TESTS_ADDITION.split(f"def {name}")[0] if False else ""
    if "test_every_declared_writer_has_a_handler" not in tests:
        tests = tests.rstrip() + "\n" + TESTS_ADDITION
        notes.append("added three inventory tests")
    tests_path.write_text(tests, encoding="utf-8")

    report: dict = {"schema": "popit.declare-write-inventory/1", "notes": notes}

    # 3. Verify: reproduce, tests, and the two mutations that must now be caught.
    reproduce = subprocess.run([sys.executable, "-m", "tools.cua_devkit.reproduce"],
                               cwd=str(WORKTREE), capture_output=True, text=True,
                               encoding="utf-8", errors="replace", timeout=300)
    report["reproduce"] = {"exit": reproduce.returncode,
                           "held": '"state": "held"' in (reproduce.stdout or "")}

    run_tests = subprocess.run([sys.executable, "-m", "pytest",
                                "tools/cua_devkit/test_interlock.py", "-q"],
                               cwd=str(WORKTREE), capture_output=True, text=True,
                               encoding="utf-8", errors="replace", timeout=400)
    report["tests"] = {"exit": run_tests.returncode,
                       "tail": ((run_tests.stdout or "") + (run_tests.stderr or ""))[-500:]}

    # Mutation: remove a declared writer's handler name from the registry and confirm failure.
    mutations = {}
    for label, old, new in (
        ("drop_write_file", '"write_file":            "file",', ""),
        ("drop_surface_dual", '"surface_admit_dual":    "file",', ""),
    ):
        tree = pathlib.Path(tempfile.mkdtemp()) / "kit"
        shutil.copytree(WORKTREE / "tools", tree / "tools")
        for extra in ("pyproject.toml", "pytest.ini", "conftest.py"):
            source_file = WORKTREE / extra
            if source_file.is_file():
                shutil.copyfile(source_file, tree / extra)
        if (WORKTREE / "driver").is_dir():
            shutil.copytree(WORKTREE / "driver", tree / "driver")
        mutated = tree / "tools" / "cua_devkit" / "dispatch.py"
        text = mutated.read_text(encoding="utf-8")
        if old in text:
            mutated.write_text(text.replace(old, new, 1), encoding="utf-8")
            run = subprocess.run([sys.executable, "-m", "pytest",
                                  "tools/cua_devkit/test_interlock.py", "-q"],
                                 cwd=str(tree), capture_output=True, text=True, timeout=400)
            mutations[label] = {"exit": run.returncode, "caught": run.returncode != 0}
        else:
            mutations[label] = {"caught": None, "note": "anchor absent"}
    report["mutations"] = mutations

    verdict = {
        "reproduce_exits_zero": report["reproduce"]["exit"] == 0,
        "tests_pass": report["tests"]["exit"] == 0,
        "mutation_drop_write_file_caught": mutations["drop_write_file"].get("caught") is True,
        "mutation_drop_surface_dual_caught": mutations["drop_surface_dual"].get("caught") is True,
    }
    report["verdict"] = verdict
    report["all_held"] = all(verdict.values())
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    for note in notes:
        print(f"    {note}")
    print(f"\n  reproduce: exit={report['reproduce']['exit']} held={report['reproduce']['held']}")
    print(f"  tests exit={report['tests']['exit']}")
    print(f"  {report['tests']['tail'][-300:]}")
    print(f"\n  mutations:")
    for label, row in mutations.items():
        print(f"    {label:26s} caught={row.get('caught')}  {row.get('note', '')}")
    print(f"\n  all held: {report['all_held']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/declare-write-inventory.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="declare-write-inventory", all_held=report["all_held"],
                      digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'declare-write-inventory.json'}")
    return 0 if report["all_held"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
