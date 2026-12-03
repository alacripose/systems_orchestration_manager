"""Declare the binary artifacts the family radio project writes, so the audit can account for them.

`probes/office_kit_audit.py` refuses `projects/family_radio/fixtures/family-chime.wav` and it is right to.
Its rule, read from the source rather than guessed:

> A run now exempts only the script's own path, and paths matching a glob the project **declares** in
> `.kit-artifacts.json`, written through the kit itself. An artifact a script leaves without being declared
> is `act-outside-kit`, and the declaration is the place to fix it — which keeps the exemption falsifiable
> instead of blanket.

That is deliberately narrow, and the reason is in the same comment: an earlier version attributed a whole
project root to one `run_script` row and reported *"every project file has a kit receipt"* while five probes
had been written straight from the editor. The audit passing by accident is worse than it failing.

So the fix is the one the rule names — **declare the artifact** — and the declaration has to be narrow
enough to mean something. What this project genuinely writes as binary, and why text cannot carry it:

  * `fixtures/*.wav` — PCM audio. `Dispatch.write_file` takes text, so a WAV cannot go through it; the
    project's whole purpose is producing audio, so the artifact class is irreducible rather than a
    convenience.
  * nothing else. Descriptors, patterns, stars and receipts are JSON and go through `write_file`.

The glob is `fixtures/*.wav` and not `fixtures/**` for exactly the reason the audit gives: a blanket
exemption is the failure it was fixed to prevent. `fixtures/` also holds pattern grids, timbres and the star,
and those must stay accounted for by their own `write_file` rows — so the declaration names the extension
that cannot be written as text, not the directory.

## What this proves

  * the declaration is written through the kit itself, as the rule requires;
  * the declared glob matches the file the audit refused and **nothing else**, checked against the real
    directory contents rather than assumed;
  * an undeclared extension in the same directory would still be refused, which is the check that the
    declaration is falsifiable rather than a blanket pass.

    python probes/declare_kit_artifacts.py --receipt
"""
from __future__ import annotations

import argparse
import fnmatch
import json
import pathlib
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

DECLARATION = {
    "schema": "popit.kit-artifacts/1",
    # The key is `globs`, and that is not cosmetic: `probes/office_kit_audit.py` reads
    # `payload.get("globs")` and silently ignores any other key. The first version of this file used
    # `artifacts` for readability and produced a declaration the audit could not see — the exemption
    # existed, the audit still refused the file, and nothing said why. A declaration in the wrong key is
    # worse than no declaration, because it looks like the problem was addressed.
    "globs": ["fixtures/*.wav"],
    "why": (
        "Dispatch.write_file takes text, so binary artifacts cannot pass through it. The project's purpose "
        "is producing audio, so WAV output is irreducible. The glob is narrowed to the extension rather "
        "than the directory: fixtures/ also holds pattern grids, timbres and stars, and those must stay "
        "accounted for by their own write_file rows."),
    "artifacts": [
        {"glob": "fixtures/*.wav",
         "kind": "pcm-audio",
         "why": ("audio output from probes/play_for_owner.py and probes/adopt_audio_and_draft.py; a WAV "
                 "carries a binary header and PCM frames and cannot be written as text"),
         "writer": "probes/play_for_owner.py, probes/adopt_audio_and_draft.py"},
    ],
    "not_declared": [
        {"pattern": "fixtures/*.json",
         "why": "JSON goes through write_file; declaring it would exempt files that must be carried"},
        {"pattern": "reports/**",
         "why": "receipts are written by write_file in every probe and must keep doing so"},
        {"pattern": "docs/**",
         "why": "prose is written by write_file; the message draft is carried that way"},
    ],
}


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
    report: dict = {"schema": "popit.declare-kit-artifacts/1", "project": BASE}

    # --- what the glob actually matches, measured ---------------------------------
    declared = [row["glob"] for row in DECLARATION["artifacts"]]
    fixtures = PROJECT / "fixtures"
    files = sorted(path for path in fixtures.rglob("*") if path.is_file()) if fixtures.is_dir() else []
    matched, unmatched = [], []
    for path in files:
        relative = path.relative_to(PROJECT).as_posix()
        if any(fnmatch.fnmatch(relative, glob) for glob in declared):
            matched.append(relative)
        else:
            unmatched.append(relative)
    report["glob_check"] = {"declared": declared, "matched": matched, "not_matched": unmatched}
    print(f"  declared globs: {declared}")
    print(f"  fixtures/ files: {len(files)}")
    for name in matched:
        print(f"    DECLARED  {name}")
    for name in unmatched:
        print(f"    carried   {name}  (by its own write_file row)")

    # Falsifiability: does the declaration refuse a file it should not cover?
    probes = [
        ("fixtures/pattern.grid.json", False),
        ("fixtures/timbres.json", False),
        ("reports/star-scoring.json", False),
        ("docs/BUFFY-MESSAGE-DRAFT.md", False),
        ("fixtures/family-chime.wav", True),
        ("fixtures/anything.wav", True),
    ]
    falsification = [{"path": probe, "declared": any(fnmatch.fnmatch(probe, glob) for glob in declared),
                      "should_be_declared": expected,
                      "correct": any(fnmatch.fnmatch(probe, glob) for glob in declared) == expected}
                     for probe, expected in probes]
    report["falsification"] = {
        "rows": falsification,
        "all_correct": all(row["correct"] for row in falsification),
        "why": ("a declaration that accepts everything is not a declaration. These rows show the glob "
                "accepts the WAV class and refuses JSON, reports and docs in the same project"),
    }
    print(f"\n  falsifiability: {len(falsification)} probe(s), all correct: "
          f"{report['falsification']['all_correct']}")
    for row in falsification:
        print(f"    {'ok ' if row['correct'] else 'BAD'} {row['path']:32s} "
              f"declared={row['declared']:<5} expected={row['should_be_declared']}")

    # --- write the declaration through the kit -------------------------------------
    result = dispatch.call("write_file",
                           {"path": f"{BASE}/.kit-artifacts.json",
                            "content": json.dumps(DECLARATION, indent=2) + "\n"})
    stored = json.loads((PROJECT / ".kit-artifacts.json").read_text(encoding="utf-8"))
    report["written"] = {"bytes": result.get("bytes"), "refusal": result.get("refusal"),
                         "reread_globs": [row["glob"] for row in stored["artifacts"]]}
    print(f"\n  declared: {result.get('bytes')} bytes -> .kit-artifacts.json")
    print(f"    re-read globs: {report['written']['reread_globs']}")

    report["verdict"] = {
        "declaration_written_through_the_kit": result.get("refusal") is None,
        "it_matches_the_refused_file": "fixtures/family-chime.wav" in matched,
        "it_does_not_match_json_or_reports": not any(
            fnmatch.fnmatch(name, declared[0]) for name in unmatched if name.endswith(".json")),
        "the_exemption_is_falsifiable": report["falsification"]["all_correct"],
        "unmatched_files_keep_their_own_rows": len(unmatched) > 0,
    }
    report["all_held"] = all(report["verdict"].values())
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"\n  verdict: {report['verdict']}")
    print(f"  all held: {report['all_held']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/kit-artifacts.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="declare-kit-artifacts",
                      globs=declared, all_held=report["all_held"], digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'kit-artifacts.json'}")
    return 0 if report["all_held"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
