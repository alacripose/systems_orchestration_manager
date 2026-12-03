"""The office's own ratchet: does every act this office performed appear in the kit's chain?

The rule in `AGENTS.md` (2026-12-02) says this office follows the full dev-kit checkout and cannot
descope from it. A rule that only exists as prose is a rule the next session argues with, so this
probe measures the claim instead:

  1. **The chain is unbroken.** Every ledger row's `prev_digest` matches the row before it, so a
     removed or reordered row is visible rather than silent.
  2. **Every file in the work product has a kit receipt.** `projects/` is where this office puts the
     things it builds. Each file there must be accounted for by a `write_file` or `run_script` row,
     or it was written by something other than the kit.
  3. **A probe is not an act.** The probes under `probes/` are authored with the editor, which the
     family names as the permitted mechanism for probe files. The kit governs the *acts* — the work
     on a project — not the authorship of the instrument that performs them. This probe says so
     explicitly rather than silently exempting itself, because an audit that quietly skips its own
     directory is the failure it exists to catch.

The audit fails by name. A file in `projects/` with no receipt is `act-outside-kit`; a broken chain
is `kit-chain-broken`; a project directory holding nothing the kit wrote is
`project-without-kit-receipts`.

    python probes/office_kit_audit.py
    python probes/office_kit_audit.py --strict   # exit 1 on any refusal
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

from devkit.ledger import Ledger, digest  # noqa: E402

SCHEMA = "popit.office-kit-audit/1"
PROJECTS = OWN / "projects"
# Rows that carry a file the kit itself wrote. `run_script` can leave artifacts behind: a script the
# kit ran is still an act the kit carried, so files appearing during a script's run are attributable
# to that run rather than counted as a bypass. Named here rather than assumed.
WRITING_TOOLS = ("write_file", "run_script")


def written_paths(rows: list[dict]) -> tuple[set[str], set[str], set[str]]:
    """Split the ledger's writes into exact file paths, declared artifact globs, and run roots.

    A `write_file` row names its exact target. A `run_script` row names only the script — and a
    script writes whatever it likes, so attributing a whole project root to one run (the previous
    version of this function) exempts files that were never written by the kit at all. Measured: a
    single `run_script` row for `projects/nvbridge/probes/wsl_probe.py` made this audit report
    `every project file has a kit receipt` while five probes had been written straight from the
    editor. That is the audit passing by accident, which is worse than failing.

    So a run now exempts only:
      * the script's own path, and
      * paths matching a glob the project **declares** in `.kit-artifacts.json`, written through
        the kit itself.

    An artifact a script leaves without being declared is `act-outside-kit`, and the declaration is
    the place to fix it — which keeps the exemption falsifiable instead of blanket.
    """
    files: set[str] = set()
    globs: set[str] = set()
    scripts: set[str] = set()
    for row in rows:
        if row.get("kind") != "call" or row.get("tool") not in WRITING_TOOLS:
            continue
        args = row.get("args") or {}
        path = str(args.get("path") or "")
        if not path:
            continue
        resolved = ((OWN / path).resolve() if not pathlib.Path(path).is_absolute()
                    else pathlib.Path(path).resolve())
        if row.get("tool") == "write_file":
            files.add(resolved.as_posix())
            continue
        scripts.add(resolved.as_posix())
    # Declarations: each project may list artifact globs its kit-run scripts produce.
    for declaration in sorted(PROJECTS.glob("*/.kit-artifacts.json")):
        try:
            payload = json.loads(declaration.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            continue
        project = declaration.parent.resolve().as_posix()
        for pattern in payload.get("globs") or []:
            globs.add(f"{project}/{pattern}")
    return files, globs, scripts


def matches_glob(path: str, patterns: set[str]) -> bool:
    """Match a resolved path against declared artifact globs (fnmatch semantics)."""
    import fnmatch

    return any(fnmatch.fnmatch(path, pattern) for pattern in patterns)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--strict", action="store_true")
    args = parser.parse_args(argv[1:])

    ledger = Ledger(OWN)
    rows = ledger.rows()
    chain = ledger.chain()
    checks: list[dict] = []

    def check(name: str, ok: bool, detail: str = "", code: str = "") -> None:
        checks.append({"check": name, "ok": bool(ok), "detail": detail, "code": code})

    # 1. The chain.
    check("kit chain unbroken", not chain.get("broken_links"),
          f"{chain.get('rows')} rows, head {str(chain.get('head'))[:26]}",
          "kit-chain-broken")

    # 2. Every office act is a kit row. The chain records calls, acts and collisions; an office with
    # no acts at all is refused rather than passed for being empty.
    acts = [row for row in rows if row.get("kind") == "act"]
    calls = [row for row in rows if row.get("kind") == "call"]
    check("the office's acts are in the chain", bool(acts) and bool(calls),
          f"act={len(acts)} call={len(calls)}", "office-acts-absent")

    # 3. Every file in the work product has a receipt or a declared artifact glob.
    files, globs, scripts = written_paths(rows)
    unaccounted: list[str] = []
    accounted = 0
    if PROJECTS.is_dir():
        for path in sorted(PROJECTS.rglob("*")):
            if not path.is_file():
                continue
            # Python bytecode is a build product, not a project artifact: it appears because someone
            # imported a module, and it is recreated from source on the next import. Counting it as
            # `act-outside-kit` makes the audit red for the act of running the project's own gate, which
            # is a check that punishes the thing it exists to encourage. Named here rather than left as a
            # blanket folder skip: `__pycache__` and `.pyc` are the whole exemption, and a stray `.py` in
            # the same folder is still counted.
            if "__pycache__" in path.parts or path.suffix == ".pyc":
                continue
            resolved = path.resolve().as_posix()
            if resolved in files or resolved in scripts or matches_glob(resolved, globs):
                accounted += 1
            else:
                unaccounted.append(path.relative_to(OWN).as_posix())
    check("every project file has a kit receipt", not unaccounted,
          f"{accounted} accounted" + (f", {len(unaccounted)} unaccounted: {unaccounted[:4]}"
                                      if unaccounted else ""),
          "act-outside-kit")

    # 4. A project directory must hold something the kit wrote, or it is a directory and not a project.
    projects = [path for path in PROJECTS.iterdir() if path.is_dir()] if PROJECTS.is_dir() else []
    empty = [path.name for path in projects
             if not any(path.resolve().as_posix() == p
                        or p.startswith(path.resolve().as_posix() + "/") for p in files)]
    check("each project holds kit-written files", not empty,
          f"{len(projects)} project(s)" + (f", no receipts: {empty}" if empty else ""),
          "project-without-kit-receipts")

    # 5. The collision record must exist, because this office did work outside the kit once and the
    # rule that followed names it. An audit that cannot see the collision it was written after is
    # not auditing the same history.
    collisions = ledger.recall(kind="collision")
    check("the out-of-kit pass is recorded as a collision", bool(collisions),
          f"{len(collisions)} collision row(s)", "collision-record-lost")

    refused = [entry for entry in checks if not entry["ok"]]
    report = {
        "schema": SCHEMA,
        "ledger": {"path": ledger.path.as_posix(), "rows": chain.get("rows"),
                   "head": chain.get("head"), "by_kind": chain.get("by_kind")},
        "checks": checks,
        "passed": len(checks) - len(refused),
        "total": len(checks),
        "refused": [entry["code"] for entry in refused],
        "state": "held" if not refused else "refused",
        "probe_dir_exemption": {
            "dir": "probes/",
            "why": ("probe files are authored with the editor, which the family names as the "
                    "permitted mechanism; the kit governs acts on a project, not the authorship of "
                    "the instrument that performs them"),
            "counts_as_bypass": False,
        },
    }
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})
    out = OWN / "probes" / "office-kit-audit.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    for entry in checks:
        print(f"  {'PASS' if entry['ok'] else 'FAIL'}  {entry['check']:44s} {entry['detail'][:50]}")
    print(f"\n  state: {report['state']} ({report['passed']}/{report['total']})")
    if report["refused"]:
        print(f"  refused: {report['refused']}")
    print(f"  digest: {report['digest']}")
    print(f"  receipt: {out}")
    return 1 if (args.strict and refused) else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
