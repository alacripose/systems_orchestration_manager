"""Reconcile `civilian-restore/tools/cua_devkit` against `popit-shell/tools/cua_devkit`.

The family rule is `family-devkits-do-not-drift`: a kit file that differs between checkouts is a collision.
`docs/devkit-scope.md` already recorded the measurement —

> `civilian-restore/tools/cua_devkit` and `popit-shell/tools/cua_devkit` disagree on all six shared files,
> and the popit-shell copy is the superset carrying `ledger`, `prose`, `surface`, `debian` and
> `setup_baseline`.

— and the office's own kit is pinned to the popit-shell copy, which `probes/devkit_drift.py` reports 7/7
held. So the office side is settled. What was never measured is the other direction: **which files differ,
by how much, and whether the difference is a superset or a divergence.**

That distinction decides the fix. If civilian-restore is a strict subset (same files, older bytes), the
reconciliation is a copy. If it carries bytes the superset does not have, a copy would **lose work**, and
that is a finding to report rather than a merge to perform.

Three measurements, in this order:

  1. **file inventory** — what each checkout has, by name, so a module present in one and absent in the
     other is named rather than counted;
  2. **byte identity per shared file** — a digest each, so "differs" is a number and not an impression;
  3. **direction of the difference** — for each divergent file, is one a superset of the other, or do they
     disagree in both directions? A superset reading comes from comparing line sets, which is the only way
     to say "carries everything the other has".

It writes nothing into either checkout. This is the measurement the copy decision needs, and doing the
copy first would be the mistake.

    python probes/reconcile_devkits.py --receipt
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()

A = pathlib.Path("F:/Documents/civilian-restore/tools/cua_devkit")
B = pathlib.Path("F:/Documents/popit-shell/tools/cua_devkit")
OFFICE = OWN / "devkit"


def inventory(root: pathlib.Path) -> dict[str, int]:
    if not root.is_dir():
        return {}
    return {path.name: path.stat().st_size
            for path in sorted(root.iterdir())
            if path.is_file() and path.suffix == ".py"}


def sha(path: pathlib.Path) -> str:
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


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
    report: dict = {"schema": "popit.reconcile-devkits/1",
                    "checkouts": {"civilian_restore": A.as_posix(), "popit_shell": B.as_posix()}}

    left, right = inventory(A), inventory(B)
    report["inventory"] = {
        "civilian_restore": left, "popit_shell": right,
        "only_in_civilian_restore": sorted(set(left) - set(right)),
        "only_in_popit_shell": sorted(set(right) - set(left)),
        "shared": sorted(set(left) & set(right)),
    }
    print(f"  civilian-restore: {len(left)} module(s)")
    print(f"  popit-shell:      {len(right)} module(s)")
    print(f"  only in civilian-restore: {report['inventory']['only_in_civilian_restore'] or 'none'}")
    print(f"  only in popit-shell:      {report['inventory']['only_in_popit_shell']}")

    # --- per shared file: identical or not, and in which direction ---------------------
    shared = report["inventory"]["shared"]
    rows = []
    for name in shared:
        a_path, b_path = A / name, B / name
        a_sha, b_sha = sha(a_path), sha(b_path)
        row = {"module": name, "civilian_restore": a_sha[:22],
               "popit_shell": b_sha[:22],
               "identical": a_sha == b_sha,
               "bytes": {"civilian_restore": a_path.stat().st_size,
                         "popit_shell": b_path.stat().st_size}}
        if a_sha != b_sha:
            a_lines = set(a_path.read_text(encoding="utf-8", errors="replace").splitlines())
            b_lines = set(b_path.read_text(encoding="utf-8", errors="replace").splitlines())
            row["direction"] = {
                "civilian_only_lines": len(a_lines - b_lines),
                "popit_only_lines": len(b_lines - a_lines),
                "civilian_has_lines_popit_lacks": bool(a_lines - b_lines),
            }
            if not (a_lines - b_lines):
                row["relationship"] = "popit-shell is a strict superset"
            elif not (b_lines - a_lines):
                row["relationship"] = "civilian-restore is a strict superset — the unexpected direction"
            else:
                row["relationship"] = "divergent: each side has lines the other lacks"
        else:
            row["relationship"] = "identical"
        rows.append(row)

    report["shared_files"] = rows
    print(f"\n  shared files: {len(shared)}")
    for row in rows:
        mark = "same " if row["identical"] else "DIFF "
        print(f"    {mark} {row['module']:16s} {row['bytes']['civilian_restore']:>7} /"
              f" {row['bytes']['popit_shell']:>7} bytes   {row['relationship']}")

    # --- the office's own copy, for completeness --------------------------------------
    office = inventory(OFFICE)
    office_identical = {}
    for name, size in office.items():
        target = B / name
        office_identical[name] = (target.is_file() and sha(OFFICE / name) == sha(target))
    report["office"] = {"modules": len(office),
                        "matches_popit_shell": office_identical}

    divergent = [row for row in rows if not row["identical"]]
    strict_subset = all(row.get("relationship") == "popit-shell is a strict superset"
                        for row in divergent) if divergent else True
    unexpected = [row["module"] for row in divergent
                  if row.get("relationship") == "civilian-restore is a strict superset — the unexpected direction"]

    report["verdict"] = {
        "checkouts_present": A.is_dir() and B.is_dir(),
        "shared_files": len(shared),
        "divergent_files": len(divergent),
        "popit_shell_is_the_superset": strict_subset,
        "civilian_restore_holds_unique_lines": any(
            row.get("direction", {}).get("civilian_has_lines_popit_lacks") for row in divergent),
        "civilian_restore_only_modules": report["inventory"]["only_in_civilian_restore"],
        "safe_to_copy_popit_over_civilian": (strict_subset
                                             and not report["inventory"]["only_in_civilian_restore"]),
        "office_matches_its_pin_source": all(office_identical.values()) if office else None,
        "unexpected_direction": unexpected,
    }
    report["why_measurement_first"] = (
        "if civilian-restore carries lines the popit-shell copy lacks, copying would LOSE work. The rule "
        "says the checkouts must not drift; it does not say which side wins, and the direction is the "
        "thing to measure before touching either."
    )
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"\n  divergent files: {len(divergent)} of {len(shared)}")
    print(f"  popit-shell is the superset: {strict_subset}")
    print(f"  civilian-restore holds lines popit lacks: "
          f"{report['verdict']['civilian_restore_holds_unique_lines']}")
    print(f"  safe to copy popit over civilian: "
          f"{report['verdict']['safe_to_copy_popit_over_civilian']}")
    print(f"  office matches its pin source: {report['verdict']['office_matches_its_pin_source']}")
    print(f"\n  {report['why_measurement_first']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/reconcile-devkits.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="reconcile-devkits",
                      divergent=len(divergent),
                      safe=report["verdict"]["safe_to_copy_popit_over_civilian"],
                      digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'reconcile-devkits.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
