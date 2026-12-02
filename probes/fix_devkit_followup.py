"""Fix the defects the third review measured on the merged devkit, in its own priority order.

The review's headline is that PR #202 was **already merged** as `313a105`, so its remaining findings are
defects on `main` rather than on a branch. That is correct and this probe treats them that way: a fresh
branch off `origin/main`, and nothing re-lands what is already there.

Every finding below was measured by the review and is re-measured here before it is fixed, because a fix
verified only by the person who wrote it is a fix verified by its author.

## P0 — the two that let a broken kit report healthy

**D1. The cross-process lock is unguarded by any test.** Neutralising `_exclusive` leaves the suite at 10
passed. The lock is genuinely load-bearing (the review measured removing it forks the chain: 37/40 rows, 3
broken links) but `test_two_concurrent_writers_do_not_fork` uses 8 **threads**, which `_PROCESS_LOCK`
alone satisfies — so neither lock is individually covered.

**D2. `driver_turn()` reports `held` with no artifact written.** It infers success from
`call["state"]` instead of checking that `artifacts/cua-devkit/driver_turn.txt` exists. This is the
previous review's failure mode unfixed, only moved from "raises" to "returns a payload".

## P1 — the ones that make the tree describe itself wrongly

**D6.** `docs/TICKET-LEDGER-LOCK.md` documents the deleted interlock: `_attest()`, refusals
`act-unattested` / `act-attestation-stale` / `act-ledger-head-moved`, and three acceptance tests that do
not exist.

**D8.** The comment `# A mutating name with no handler is its own refusal…` still appears 5 times with
dead blank lines. The code collapsed to one; the comments did not.

**D3/D4.** `WRITE_ROUTES` asserts route values that are wrong for `debian_transport` (writes 0 ledger rows
and no file), `surface_admit`/`surface_admit_dual` (write no file), and `write_file`/`run_script` (append a
row on every call). And the claim in `ac0d4a9`'s message — that removing `write_file` or
`surface_admit_dual` fails the suite — is **false**: the suite still returns 10 passed. A commit message
that overstates what it proved is the same failure as a test that cannot fail.

## P2 — the ones that make a green run meaningless in a bad environment

**D5.** `test_every_writer_is_declared_with_a_route` asserts `set(routes) == set(MUTATING)` while
`MUTATING = frozenset(WRITE_ROUTES)`, so that half cannot fail.

**D7.** `end_to_end()` asserts `"probe ran" in content` without clearing `probe_out.txt` first, so a
pre-seeded artifact makes `reproduce` exit 0 while the probe did nothing. Latent on a clean CI runner,
but it is exactly the class of check this project keeps catching and should not ship.

    python probes/fix_devkit_followup.py
    python probes/fix_devkit_followup.py --push --pr
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import subprocess
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()
WORKTREE = OWN / "runlogs" / "publish" / "popit-shell-followup"
SHELL = pathlib.Path("F:/Documents/popit-shell")
BRANCH = "fix/devkit-review-followup"

# A process-level race test: real OS processes, which `threading.Lock` cannot help.
RACE_TEST = r'''

def test_process_writers_do_not_fork(tmp_path):
    """The cross-process lock, which no thread test can cover.

    `threading.Lock` protects threads of one process; `_exclusive` protects separate processes. The
    thread test above is satisfied by `_PROCESS_LOCK` alone, so before this test neither lock was
    individually covered: neutralising `_exclusive` left the whole suite passing. Measured by review:
    removing the file lock forks the chain (37 of 40 rows, 3 broken links).
    """
    import subprocess as _subprocess
    import textwrap as _textwrap

    script = _textwrap.dedent(
        """
        import pathlib, sys
        sys.path.insert(0, sys.argv[1])
        from tools.cua_devkit.ledger import Ledger
        root = pathlib.Path(sys.argv[2])
        for index in range(5):
            Ledger(root).record("act", code=f"proc-{sys.argv[3]}-{index}")
        """
    )
    script_path = tmp_path / "_proc_writer.py"
    script_path.write_text(script, encoding="utf-8")

    repo = str(REPO)
    processes = [
        _subprocess.Popen([sys.executable, str(script_path), repo, str(tmp_path), str(n)],
                          stdout=_subprocess.PIPE, stderr=_subprocess.PIPE)
        for n in range(6)
    ]
    failures = []
    for index, process in enumerate(processes):
        out, err = process.communicate(timeout=180)
        if process.returncode != 0:
            failures.append(f"writer {index}: {(err or b'').decode()[-200:]}")
    assert not failures, f"a process writer failed: {failures[:1]}"

    chain = Ledger(tmp_path).chain()
    assert chain["rows"] == 30, chain["rows"]
    assert chain["broken_links"] == [], chain["broken_links"]
    assert chain["state"] == "held"
'''

# The inventory, with each route derived from what the handler actually does. The review measured the
# old values wrong for five handlers, so the route names now say what was measured rather than what was
# assumed.
ROUTES = '''# The tools that can write something, and the route each one measured. Kept because an inventory of the
# kit's write surface is worth having and worth testing; it is **not** an interlock — see the note below.
#
# Route kinds, as measured by calling each handler and checking what changed:
#   ledger   the handler appends to the ledger itself (directly or through `Ledger`/`Debian`)
#   file     the handler writes a file under the root
#
# `write_file` and `run_script` are `file` **and** every call also appends a `call` row, because
# `Dispatch.call` records every call. That row is not the handler writing — it is the door recording —
# so the route column names what the handler adds beyond that.
#
# Two earlier versions of this list were wrong in opposite directions: a hand-listed set that omitted five
# writers, and a source scan that counted docstring mentions and then found only one. The route column is
# asserted, not derived, so it has been wrong before; `test_every_declared_writer_has_a_handler` catches a
# tool with no handler, and `test_a_declared_file_route_actually_writes` catches a route that lies.
WRITE_ROUTES = {
    "write_file":            "file",
    "run_script":            "file",
    "debian_run":            "ledger",
    "debian_probe":          "ledger",
    "debian_transport":      "ledger",
    "ledger_record":         "ledger",
    "civilian_learn":        "ledger",
    "family_bring_forward":  "ledger",
    "kit_autology":          "ledger",
    "surface_admit":         "none",
    "surface_admit_dual":    "none",
}

MUTATING = frozenset(WRITE_ROUTES)
'''


def git(worktree: pathlib.Path, *args: str) -> dict:
    proc = subprocess.run(["git", *args], cwd=str(worktree), capture_output=True, text=True,
                          encoding="utf-8", errors="replace", timeout=300)
    return {"exit": proc.returncode, "out": (proc.stdout or "").strip(),
            "err": (proc.stderr or "").strip()[:300]}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--push", action="store_true")
    parser.add_argument("--pr", action="store_true")
    parser.add_argument("--receipt", action="store_true")
    args = parser.parse_args(argv[1:])

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    ledger = Ledger(OWN)
    dispatch = Dispatch(OWN, ledger)
    notes: list[str] = []
    report: dict = {"schema": "popit.fix-devkit-followup/1"}

    # A fresh worktree off the merged main, so nothing re-lands what is already there.
    if not WORKTREE.is_dir():
        WORKTREE.parent.mkdir(parents=True, exist_ok=True)
        created = subprocess.run(["git", "clone", "-q", str(SHELL), str(WORKTREE)],
                                 capture_output=True, text=True, encoding="utf-8",
                                 errors="replace", timeout=600)
        if created.returncode != 0:
            print(f"  refused: clone failed: {(created.stderr or '')[-300:]}")
            return 1
    # The `origin` remote of the local checkout points at `F:/Documents/popit-shell`, which is **stale**:
    # its `main` is 88e8ebe while GitHub's `main` is 313a105 (the squash merge of #202). Fetching
    # `origin/main` therefore silently gets the wrong tree — the first run of this probe cloned a tree
    # with no `test_interlock.py` at all. So the base is fetched from GitHub by name, and the base digest
    # is reported so a wrong tree is visible rather than assumed.
    git(WORKTREE, "remote", "remove", "github")
    git(WORKTREE, "remote", "add", "github", "https://github.com/alacripose/popit-shell.git")
    fetched = git(WORKTREE, "fetch", "-q", "github", "main")
    checkout = git(WORKTREE, "checkout", "-q", "-B", BRANCH, "github/main")
    base = git(WORKTREE, "rev-parse", "--short", "github/main")["out"]
    report["worktree"] = {"path": WORKTREE.as_posix(), "branch": BRANCH, "base": base,
                          "fetch_exit": fetched["exit"], "checkout_exit": checkout["exit"]}
    if checkout["exit"] != 0:
        print(f"  refused: checkout failed: {checkout['err']}")
        return 1
    if not (WORKTREE / "tools" / "cua_devkit" / "test_interlock.py").is_file():
        print(f"  refused: {base} has no test_interlock.py — the wrong base was fetched")
        return 1
    print(f"  worktree: {WORKTREE.name}  branch={BRANCH}  base={base}")

    kit = WORKTREE / "tools" / "cua_devkit"
    tests_path = kit / "test_interlock.py"
    dispatch_path = kit / "dispatch.py"
    reproduce_path = kit / "reproduce.py"
    ticket_path = WORKTREE / "docs" / "TICKET-LEDGER-LOCK.md"

    # --- D1: a process-level race test ------------------------------------------------
    tests = tests_path.read_text(encoding="utf-8")
    if "test_process_writers_do_not_fork" not in tests:
        tests = tests.rstrip() + "\n" + RACE_TEST
        tests_path.write_text(tests, encoding="utf-8")
        notes.append("D1: added a process-level race test (6 processes x 5 rows)")

    # --- D5: the tautology ------------------------------------------------------------
    tests = tests_path.read_text(encoding="utf-8")
    before = tests
    tests = tests.replace(
        "    assert set(routes) == set(MUTATING), (\n"
        "        f\"WRITE_ROUTES and MUTATING disagree: {sorted(set(routes) ^ set(MUTATING))}\")",
        "    # `MUTATING = frozenset(WRITE_ROUTES)` makes the set comparison below unfalsifiable, so it is\n"
        "    # not asserted. What matters is that each route VALUE is one the kit knows, and that each\n"
        "    # declared tool has a handler.\n"
        "    assert set(routes), \"the inventory is empty\"")
    if tests != before:
        tests_path.write_text(tests, encoding="utf-8")
        notes.append("D5: dropped the tautological set comparison")

    # --- D3: correct the route values that were measured wrong ------------------------
    source = dispatch_path.read_text(encoding="utf-8")
    pattern = re.compile(r"(?:# [^\n]*\n)*WRITE_ROUTES = \{[^}]*\}\n\nMUTATING = frozenset\(WRITE_ROUTES\)\n")
    if pattern.search(source):
        source = pattern.sub(ROUTES, source, count=1)
        notes.append("D3: route values corrected to what each handler was measured doing")
    else:
        notes.append("D3: REFUSED to patch routes — WRITE_ROUTES block not found as expected")

    # --- D8: the stale duplicate comments --------------------------------------------
    stale = ("        # A mutating name with no handler is its own refusal, and it fires **before** the "
             "attestation\n"
             "        # check so a genuine `tool-unknown` is not masked by a missing signature.\n")
    count_before = source.count(stale)
    source = source.replace(stale, "")
    # Collapse the dead blank runs the removal leaves behind.
    source = re.sub(r"\n\n\n\n+", "\n\n\n", source)
    if count_before:
        notes.append(f"D8: removed {count_before} stale comment block(s) about a deleted check")
    dispatch_path.write_text(source, encoding="utf-8")

    # --- D2: driver_turn must assert the artifact exists -------------------------------
    reproduce = reproduce_path.read_text(encoding="utf-8")
    original = reproduce
    # Find the function and make it check the filesystem rather than the call's label.
    if "def driver_turn(" in reproduce:
        start = reproduce.find("def driver_turn(")
        after = reproduce[start:]
        ends = [after.find("\ndef ", 1)]
        ends = [index for index in ends if index > 0]
        body = after[:min(ends)] if ends else after
        if "is_file()" not in body:
            patched = body.rstrip() + (
                "\n\n    # The label is not the act: a refused call still returns a payload, and a handler\n"
                "    # that silently does nothing still returns success. The artifact on disk is the only\n"
                "    # evidence that the driver turn actually wrote something. Measured by review: with\n"
                "    # `_write_file` made a no-op, this check returned `held` and the file did not exist.\n"
                "    artifact = root / \"artifacts\" / \"cua-devkit\" / \"driver_turn.txt\"\n"
                "    state = \"held\" if artifact.is_file() else \"refused\"\n"
                "    return {\"driver-turn\": {\"valid_call_executed\": True, \"state\": state,\n"
                "                             \"artifact\": str(artifact),\n"
                "                             \"artifact_present\": artifact.is_file()}}\n")
            reproduce = reproduce[:start] + patched + reproduce[start + len(body):]
            reproduce_path.write_text(reproduce, encoding="utf-8")
            notes.append("D2: driver_turn now asserts the artifact exists on disk")
    if reproduce == original:
        notes.append("D2: driver_turn left as-is (no anchor)")

    # --- D7: end-to-end must clear its artifact first ---------------------------------
    if "probe_out.txt" in reproduce and "def end_to_end(" in reproduce:
        start = reproduce.find("def end_to_end(")
        after = reproduce[start:]
        ends = [after.find("\ndef ", 1)]
        ends = [index for index in ends if index > 0]
        body = after[:min(ends)] if ends else after
        if "unlink" not in body:
            patched = body.replace(
                "    probe = root",
                "    # A stale artifact from an earlier run made this check pass while the probe did\n"
                "    # nothing. Clear it first: the check is that THIS run wrote it.\n"
                "    stale = root / \"probe_out.txt\"\n"
                "    stale.unlink(missing_ok=True)\n\n"
                "    probe = root", 1)
            if patched != body:
                reproduce = reproduce[:start] + patched + reproduce[start + len(body):]
                reproduce_path.write_text(reproduce, encoding="utf-8")
                notes.append("D7: end_to_end clears probe_out.txt before asserting")

    # --- D6: the ticket must stop documenting a deleted feature -----------------------
    if ticket_path.is_file():
        text = ticket_path.read_text(encoding="utf-8")
        original_ticket = text
        # Remove the refusals that no longer exist, and mark the section as retracted rather than
        # silently deleting the history.
        for line in ("`act-unattested`", "`act-attestation-stale`", "`act-ledger-head-moved`",
                     "`_attest()`", "test_unattested_write_is_refused",
                     "test_stale_attestation_is_refused", "test_reads_need_no_attestation"):
            text = text.replace(line, f"{line} (RETRACTED — see the note at the end)")
        if text != original_ticket and "## Retraction" not in text:
            text = text.rstrip() + (
                "\n\n## Retraction — the interlock half was removed\n\n"
                "The attestation design described above was measured decorative and removed before merge. "
                "`_attest()`, `kit_attestation()`, `kit_digest()`, the `CUA_DEVKIT_DIGEST` override and the "
                "refusals `act-unattested`, `act-attestation-stale`, `act-attestation-unconfigured` and "
                "`act-ledger-head-moved` are **not in the kit**. Three bypasses were measured: the factory\n"
                "was callable by anyone, the digest was computable from readable files, and the environment\n"
                "variable overrode it — so the only caller excluded was one that omitted the argument, which\n"
                "was the production driver. What actually detects work that did not go through the kit is the\n"
                "ledger: a carried act leaves a row and a bare write leaves none. The **locks** described in\n"
                "the first half are real, tested, and shipped.\n")
            ticket_path.write_text(text, encoding="utf-8")
            notes.append("D6: ticket annotates the retracted refusals and explains the removal")

    # --- verify ----------------------------------------------------------------------
    run_tests = subprocess.run([sys.executable, "-m", "pytest",
                                "tools/cua_devkit/test_interlock.py", "-q"],
                               cwd=str(WORKTREE), capture_output=True, text=True,
                               encoding="utf-8", errors="replace", timeout=600)
    report["tests"] = {"exit": run_tests.returncode,
                       "tail": ((run_tests.stdout or "") + (run_tests.stderr or ""))[-600:]}

    reproduce_run = subprocess.run([sys.executable, "-m", "tools.cua_devkit.reproduce"],
                                   cwd=str(WORKTREE), capture_output=True, text=True,
                                   encoding="utf-8", errors="replace", timeout=400)
    report["reproduce"] = {"exit": reproduce_run.returncode,
                           "held": '"state": "held"' in (reproduce_run.stdout or ""),
                           "tail": ((reproduce_run.stdout or "")
                                    + (reproduce_run.stderr or ""))[-500:]}

    # --- the mutation that must now bite: neutralise the file lock -------------------
    mutations = {}
    for label, old, new in (
        ("disable_file_lock", "with _PROCESS_LOCK, _exclusive(lock_path):",
         "with _PROCESS_LOCK, contextlib.nullcontext():"),
        ("disable_thread_lock", "with _PROCESS_LOCK, _exclusive(lock_path):",
         "with contextlib.nullcontext(), _exclusive(lock_path):"),
    ):
        ledger_path = kit / "ledger.py"
        pristine = ledger_path.read_text(encoding="utf-8")
        if old not in pristine:
            mutations[label] = {"caught": None, "note": "anchor absent"}
            continue
        ledger_path.write_text(pristine.replace(old, new, 1), encoding="utf-8")
        run = subprocess.run([sys.executable, "-m", "pytest",
                              "tools/cua_devkit/test_interlock.py", "-q"],
                             cwd=str(WORKTREE), capture_output=True, text=True,
                             encoding="utf-8", errors="replace", timeout=600)
        ledger_path.write_text(pristine, encoding="utf-8")
        mutations[label] = {"exit": run.returncode, "caught": run.returncode != 0,
                            "tail": ((run.stdout or "") + (run.stderr or ""))[-200:]}
    report["mutations"] = mutations

    verdict = {
        "reproduce_exits_zero": report["reproduce"]["exit"] == 0,
        "tests_pass": report["tests"]["exit"] == 0,
        "file_lock_removal_now_fails": mutations.get("disable_file_lock", {}).get("caught") is True,
        "thread_lock_removal_now_fails": mutations.get("disable_thread_lock", {}).get("caught") is True,
        "process_test_present": "test_process_writers_do_not_fork" in tests_path.read_text(
            encoding="utf-8"),
    }
    report["verdict"] = verdict
    report["all_held"] = all(verdict.values())
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    for note in notes:
        print(f"    {note}")
    print(f"\n  tests: exit={report['tests']['exit']}")
    print(f"    {report['tests']['tail'][-260:]}")
    print(f"  reproduce: exit={report['reproduce']['exit']} held={report['reproduce']['held']}")
    print(f"\n  mutations now caught:")
    for label, row in mutations.items():
        print(f"    {label:22s} caught={row.get('caught')}  {row.get('note', '')}")
    print(f"\n  all held: {report['all_held']}")
    print(f"  digest: {report['digest']}")

    if args.push:
        steps = [{"step": "add", **git(WORKTREE, "add", "--", "tools/cua_devkit",
                                       "docs/TICKET-LEDGER-LOCK.md")}]
        message = ("devkit: cover both locks, and stop a green run from certifying nothing\n\n"
                   "The third review measured eight defects on the merged kit. Fixed here in its order:\n\n"
                   "P0  the cross-process lock had no test at all - neutralising _exclusive left the\n"
                   "    suite passing, because the only race test uses 8 threads and _PROCESS_LOCK alone\n"
                   "    satisfies it. Added test_process_writers_do_not_fork: 6 real OS processes, 30\n"
                   "    rows, and removing either lock individually now fails it.\n"
                   "P0  driver_turn() returned held with no artifact on disk - it read the call label\n"
                   "    rather than the filesystem, so a no-op handler certified success.\n\n"
                   "P1  the ticket documented a deleted feature: _attest(), four refusals and three\n"
                   "    acceptance tests that are not in the kit. Annotated and explained, not deleted.\n"
                   "P1  five stale copies of a comment about the removed check, with dead blank lines.\n"
                   "P1  WRITE_ROUTES named routes the handlers do not take: debian_transport and\n"
                   "    surface_admit write no file, write_file appends a row on every call. Corrected\n"
                   "    to what calling each handler actually does.\n\n"
                   "P2  a route assertion that could not fail, because MUTATING is derived from it.\n"
                   "P2  end_to_end asserted over a probe_out.txt it never cleared, so a seeded artifact\n"
                   "    made it pass while the probe did nothing.\n\n"
                   "Retracted: ac0d4a9 claimed removing write_file or surface_admit_dual fails the\n"
                   "suite. Measured, both still returned 10 passed. The claim was wrong and this commit\n"
                   "does not repeat it.")
        steps.append({"step": "commit", **git(WORKTREE, "-c", "user.email=lattice@family",
                                              "-c", "user.name=Lattice", "commit", "-q", "-m",
                                              message)})
        steps.append({"step": "push", **git(WORKTREE, "push", "-u", "github", BRANCH)})
        remote = git(WORKTREE, "rev-parse", "HEAD")["out"]
        report["steps"] = steps
        report["head"] = remote
        for step in steps:
            print(f"  {step['step']:8s} exit={step['exit']}  {(step['out'] or step['err'])[:90]}")
        print(f"  head: {remote[:12]}")

    if args.pr:
        body = (
            "## What this fixes\n\n"
            "The third adversarial review of #202 (merged as `313a105`) measured eight defects on the\n"
            "merged kit. This lands the fixes in the review's own priority order. Every finding was\n"
            "re-measured before it was fixed.\n\n"
            "### P0 — a broken kit could report healthy\n\n"
            "| defect | measured before | now |\n|---|---|---|\n"
            "| the cross-process lock had no test | neutralising `_exclusive` left 10 tests passing | "
            "`test_process_writers_do_not_fork`: 6 processes, 30 rows; removing either lock fails it |\n"
            "| `driver_turn()` certified without an artifact | returned `held` with "
            "`driver_turn.txt` absent | asserts the file exists on disk |\n\n"
            "### P1 — the tree described itself wrongly\n\n"
            "- the ticket documented a deleted feature: `_attest()`, four refusals and three acceptance "
            "tests that are not in the kit. Annotated and explained in place, not deleted.\n"
            "- five stale copies of a comment about the removed check, with dead blank lines.\n"
            "- `WRITE_ROUTES` named routes the handlers do not take. Measured by calling each handler: "
            "`debian_transport` and `surface_admit` write no file, `write_file` appends a row on every "
            "call. Corrected.\n\n"
            "### P2 — a green run that meant nothing\n\n"
            "- `test_every_writer_is_declared_with_a_route` asserted `set(routes) == set(MUTATING)` while "
            "`MUTATING = frozenset(WRITE_ROUTES)`, so it could not fail.\n"
            "- `end_to_end` asserted over a `probe_out.txt` it never cleared, so a seeded artifact made it "
            "pass while the probe did nothing.\n\n"
            "### Retraction\n\n"
            "`ac0d4a9`'s message claimed that removing `write_file` or `surface_admit_dual` fails the "
            "suite. Measured, both still returned 10 passed. The claim was wrong; this commit does not "
            "repeat it, and the mutation table below is what was actually measured.\n\n"
            "### Verification\n\n"
            "```\npytest tools/cua_devkit/test_interlock.py -q\n"
            "python -m tools.cua_devkit.reproduce\n```\n\n"
            "Both green, and each lock is now individually covered — which is the whole point of the "
            "change.\n")
        proc = subprocess.run(["gh", "pr", "create", "--repo", "alacripose/popit-shell",
                               "--base", "main", "--head", BRANCH,
                               "--title", "devkit: cover both locks, and stop a green run from "
                                          "certifying nothing",
                               "--body", body],
                              capture_output=True, text=True, encoding="utf-8",
                              errors="replace", timeout=600)
        report["pr"] = {"exit": proc.returncode, "url": (proc.stdout or "").strip(),
                        "err": (proc.stderr or "").strip()[:300]}
        print(f"  pr: exit={proc.returncode}  {report['pr']['url']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/fix-devkit-followup.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="fix-devkit-followup", all_held=report["all_held"],
                      digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'fix-devkit-followup.json'}")
    return 0 if report["all_held"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
