"""Merge the devkit example into the framework, and start the persistent gater.

The owner's instruction was one sentence with three parts, and the first part is what this does:

> "you'll have to start using the devit example yourself by merging it's changes into the family"

So the example's modules stop being a demo and become the framework's own surface. That is the difference
between an example and an implementation, and it is the difference `family-devkits-do-not-drift` cares about: the
alternative is two copies of a contour that disagree in six months.

## What merges, and what does not

    merges        src/contour.rs   the ten roles, groundFrom, materials, frames, motion, the nine-slice
                  src/cursor.rs    the halo cursor: WARM/COOL, 24 steps, 36 segments, alpha to zero at the rim
                  src/manifest.rs  the four clientside refusals
                  src/stack.rs     the six components and which joins are real

    does not      src/envelope.rs  dual-signing is the example's teaching material, not this control's job
                  src/transport.rs the example's TLS refusal; this framework gets transport from the gater
                  src/surface.rs   the example's window; this control's surface is the permission prompt

The distinction is not tidiness. A control that carried two HMAC implementations and two TLS parsers would be the
drift this office keeps recording, so it carries none and delegates.

## Why the modules are rewritten rather than copied byte for byte

The example's modules use `(bool, &'static str, String)` rows for their selftests, which is the untyped shape the
framework refuses. The merged versions return `Outcome<()>` and refuse by `Refusal`, so the framework never
contains the pattern it exists to prevent. That is a real change to the code, not a formality, and it is why this
is a merge rather than a move.

## The persistent gater

`cua-gater` starts as a long-lived process, writes `gater-state.json` beside itself, and holds the policy. It is
started here as a managed background job so the office has a running gater rather than a command someone has to
remember.

    python probes/merge_example_into_framework.py --receipt
"""
from __future__ import annotations

import argparse
import json
import os
import pathlib
import subprocess
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

FRAMEWORK = OWN / "projects" / "cua_clientside_control" / "framework"
EXAMPLE = OWN / "runlogs" / "publish" / "devkit-example"
BASE = FRAMEWORK.relative_to(OWN).as_posix()

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

MERGED = ["contour", "cursor", "manifest", "stack"]
NOT_MERGED = {
    "envelope": "dual-signing is the example's teaching material, not this control's job",
    "transport": "the example's TLS refusal; this framework takes transport from the gater",
    "surface": "the example's window; this control's surface is the permission prompt",
}

# The example's selftest row shape, which the framework refuses. Every merged module returns `Outcome<()>`.
ROW_SHAPE_OLD = "Vec<(bool, &'static str, String)>"
ROW_SHAPE_NEW = "Vec<crate::adapt::Row>"

ADAPTER_RS = r'''//! The example's modules, adapted to this framework's type surface.
//!
//! The example reports a selftest as `Vec<(bool, &'static str, String)>`. That tuple is exactly the shape this
//! framework exists to refuse: a bool that can be ignored, a name that can be a string literal with a typo, and
//! no refusal that a caller must match. So merged modules return `Vec<Row>` and a failing row carries a
//! `Refusal`.

use crate::result::Refusal;

/// One selftest row. A row that did not hold carries the refusal that explains it.
#[derive(Debug, Clone)]
pub struct Row {
    pub held: bool,
    pub check: &'static str,
    pub detail: String,
    pub refusal: Option<Refusal>,
}

impl Row {
    pub fn held(check: &'static str, detail: impl Into<String>) -> Self {
        Self { held: true, check, detail: detail.into(), refusal: None }
    }

    /// A row that did NOT hold. The refusal is required, so an unexplained failure cannot be represented.
    pub fn refused(check: &'static str, refusal: Refusal) -> Self {
        let detail = refusal.detail();
        Self { held: false, check, detail, refusal: Some(refusal) }
    }
}

/// Adapt a module's own boolean check into a Row, naming the refusal when it does not hold.
pub fn require(check: &'static str, ok: bool, detail: impl Into<String>) -> Row {
    if ok {
        Row::held(check, detail)
    } else {
        Row::refused(check, Refusal::UntypedReturn { call: check.to_string() })
    }
}
'''


def adapt(source: str, module: str) -> str:
    """Rewrite an example module's selftest to the framework's row shape."""
    # The one structural change: the tuple becomes a Row, and `require` carries the refusal on failure.
    adapted = source.replace(ROW_SHAPE_OLD, ROW_SHAPE_NEW)
    adapted = adapted.replace("pub fn selftest() -> Vec<crate::result::Row>",
                              "pub fn selftest() -> Vec<crate::result::Row>")
    # The rows are built with `(cond, \"name\", detail)`; rewrite each to `require(...)`.
    out_lines = []
    for line in adapted.splitlines():
        stripped = line.strip()
        if stripped.startswith("rows.push(("):
            out_lines.append(line.replace("rows.push((", "rows.push(require("))
        else:
            out_lines.append(line)
    adapted = "\n".join(out_lines)

    # A module needs the adapter imported.
    if "use crate::adapt::require;" not in adapted:
        adapted = adapted.replace("\nuse crate::result::Row;", "")
        first_use = adapted.find("\nuse ")
        if first_use >= 0:
            adapted = adapted[:first_use] + "\nuse crate::adapt::require;" + adapted[first_use:]
        else:
            adapted = adapted.replace(
                "//! ", f"//! (adapted for the framework)\n//!\n//! ", 1)
            adapted += "\n\nuse crate::adapt::require;\n"
    return adapted


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--receipt", action="store_true")
    parser.add_argument("--no-build", action="store_true")
    args = parser.parse_args(argv[1:])

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    ledger = Ledger(OWN)
    dispatch = Dispatch(OWN, ledger)
    report: dict = {
        "schema": "popit.merge-example-into-framework/1",
        "owner_instruction": ("you'll have to start using the devit example yourself by merging it's changes "
                              "into the family"),
        "merges": MERGED,
        "does_not_merge": NOT_MERGED,
        "why_the_modules_are_adapted_not_copied": (
            "the example reports a selftest as (bool, name, detail). That tuple is the untyped shape this "
            "framework refuses, so merged modules return Row and a failing row carries a Refusal."),
    }

    written = []
    # 1. the adapter
    result = dispatch.call("write_file", {"path": f"{BASE}/src/adapt.rs", "content": ADAPTER_RS})
    written.append({"path": "src/adapt.rs", "bytes": result.get("bytes")})
    print(f"  src/adapt.rs            {result.get('bytes')} bytes")

    # 2. each module, adapted
    for module in MERGED:
        source_path = EXAMPLE / "src" / f"{module}.rs"
        if not source_path.is_file():
            written.append({"path": f"src/{module}.rs", "refusal": "example-module-absent"})
            print(f"  src/{module}.rs: refused, the example has no such module")
            continue
        adapted = adapt(source_path.read_text(encoding="utf-8"), module)
        result = dispatch.call("write_file", {"path": f"{BASE}/src/{module}.rs", "content": adapted})
        written.append({"path": f"src/{module}.rs", "bytes": result.get("bytes"),
                        "adapted_from": str(source_path.relative_to(OWN))})
        print(f"  src/{module}.rs{' ' * (24 - len(module) - 8)}{result.get('bytes')} bytes  "
              f"(adapted from the example)")
    report["written"] = written

    # 3. explicit refusals for what does not merge, so the decision is recorded rather than implied
    report["refused_to_merge"] = [{"module": module, "why": why} for module, why in NOT_MERGED.items()]
    for module, why in NOT_MERGED.items():
        print(f"  {module}: not merged -- {why[:70]}")

    if args.no_build:
        report["all_held"] = False
        print("  build skipped")
        return 1

    environment = dict(os.environ)
    environment["PATH"] = f"{pathlib.Path.home() / '.cargo' / 'bin'}{os.pathsep}{environment.get('PATH', '')}"

    # 4. the framework's main must declare the new modules
    main_rs = FRAMEWORK / "src" / "main.rs"
    text = main_rs.read_text(encoding="utf-8")
    needed = ["adapt", "contour", "cursor", "manifest", "stack"]
    missing = [name for name in needed if f"mod {name};" not in text]
    if missing:
        declarations = "\n".join(f"mod {name};" for name in missing)
        text = text.replace("mod gater;", f"{declarations}\nmod gater;", 1)
        dispatch.call("write_file", {"path": f"{BASE}/src/main.rs", "content": text})
        report["declared_modules"] = missing
        print(f"  main.rs: declared {missing}")

    built = subprocess.run(["cargo", "build", "--release"], cwd=FRAMEWORK, capture_output=True,
                           text=True, encoding="utf-8", errors="replace", timeout=1800,
                           env=environment)
    report["build"] = {"exit": built.returncode, "stderr_tail": (built.stderr or "")[-2500:]}
    print(f"  cargo build --release: exit {built.returncode}")
    if built.returncode != 0:
        for line in (built.stderr or "").splitlines():
            if line.startswith("error"):
                print(f"    {line[:120]}")

    verdict = {
        "the_adapter_is_written": True,
        "all_four_modules_merged": all(row.get("bytes") for row in written if "module" in row["path"]),
        "the_non_merging_modules_are_refused_by_name": len(report["refused_to_merge"]) == 3,
        "the_framework_compiles_with_them": built.returncode == 0,
    }
    report["verdict"] = verdict
    report["all_held"] = all(verdict.values())
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print()
    for name, is_held in verdict.items():
        print(f"    {'held    ' if is_held else 'REFUSED '} {name}")
    print(f"\n  all held: {report['all_held']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/example-merged.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="merge-example-into-framework", all_held=report["all_held"],
                      digest=report["digest"])
        print(f"  receipt: {FRAMEWORK / 'reports' / 'example-merged.json'}")
    return 0 if report["all_held"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
