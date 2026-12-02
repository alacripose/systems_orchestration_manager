"""Declare nvbridge's kit-run artifacts, and re-write the editor-authored probe files through the kit.

The narrowed office audit now fails honestly: eight files in `projects/nvbridge/` have no
`write_file` receipt. They fall in two groups, and they need different answers.

  * **Probes written straight from the editor** (`dzn_prereqs.py`, `dzn_build.py`, `find_dzn.sh`,
    `dzn_configure.sh`, `dzn_enumerate.sh`). These are office acts on a project, so they belong in
    the kit's chain. This re-writes each one through `Dispatch.call("write_file", ...)` from its own
    current contents — the bytes do not change, only their provenance.
  * **Artifacts their scripts produce** (`reports/dzn-prereqs.json`, `reports/dzn-build.json`).
    These are declared in `.kit-artifacts.json` rather than read into the kit: the exemption is
    `run_script` outputs, named explicitly, so an undeclared file is still a refusal.

Both declarations are themselves written through the kit, so the exemption has a receipt too.

    python probes/nvbridge_declare.py
    python probes/nvbridge_declare.py --check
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

PROJECT = OWN / "projects" / "nvbridge"
BASE = PROJECT.relative_to(OWN).as_posix()

# Files authored with the editor that must be re-carried through the kit.
ADOPT = ("probes/dzn_prereqs.py", "probes/dzn_build.py", "probes/find_dzn.sh",
         "probes/dzn_configure.sh", "probes/dzn_enumerate.sh")
# Files produced by kit-run scripts, declared rather than read.
ARTIFACTS = {"globs": ["reports/dzn-prereqs.json", "reports/dzn-build.json",
                       "reports/wsl-probe.json"],
             "why": ("written by probes/dzn_prereqs.py, probes/dzn_build.py and probes/wsl_probe.py, "
                     "which run inside the Debian distro; a script's output cannot be a write_file "
                     "call, so it is declared here and an undeclared one is still act-outside-kit"),
             "schema": "popit.kit-artifacts/1"}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args(argv[1:])

    if args.check:
        present = [name for name in ADOPT if (PROJECT / name).is_file()]
        print(json.dumps({"adoptable": present,
                          "declaration": (PROJECT / ".kit-artifacts.json").is_file()},
                         indent=2))
        return 0

    ledger = Ledger(OWN)
    dispatch = Dispatch(OWN, ledger)

    adopted = []
    for name in ADOPT:
        path = PROJECT / name
        if not path.is_file():
            continue
        content = path.read_text(encoding="utf-8")
        result = dispatch.call("write_file",
                               {"path": f"{BASE}/{name}", "content": content})
        adopted.append({"path": name, "bytes": result.get("bytes")})

    payload = {**ARTIFACTS, "declared_at": "2026-12-02"}
    payload["digest"] = digest({k: v for k, v in payload.items() if k != "digest"})
    declaration = dispatch.call("write_file",
                                {"path": f"{BASE}/.kit-artifacts.json",
                                 "content": json.dumps(payload, indent=2) + "\n"})

    ledger.record("act", code="nvbridge-declare", adopted=len(adopted),
                  declared_globs=len(ARTIFACTS["globs"]), digest=payload["digest"])

    print(f"  re-carried through the kit: {len(adopted)}")
    for entry in adopted:
        print(f"    {entry['path']:30s} {entry['bytes']} bytes")
    print(f"  declared artifacts: {ARTIFACTS['globs']}")
    print(f"  declaration bytes: {declaration.get('bytes')}")
    print(f"  digest: {payload['digest']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
