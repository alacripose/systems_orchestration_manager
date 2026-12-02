"""Record what the family's devkit gate actually is, and what it is not.

After four failed searches (a module named `gater`, a service named `gater`, the refusal codes in four
repos, and the driver tree), the owner's wording finally landed: the gate is *"a cua driver probe in
the family that I told buffy to make to ensure that it didn't do work outside of the devkit"*.

It is `civilian-restore/probes/session_account.py`, 230 lines, and it is the *session account*: it
walks the session day's files under `civilian-restore` and `popit-shell`, classifies each one, and
raises named refusals for work that did not go through the kit. Measured from its own source:

    LEDGER = POPIT / "runlogs" / "cua-devkit" / "ledger.jsonl"        # it reads the kit's ledger
    HEREDOC = re.compile(r"<<-?\\s*['\\"]?[A-Z]{2,}")                  # it finds heredocs
    EXTERNAL = ("wsl.exe", "openssl", "cloudflared", "curl", "netstat")

    def classify(path, base) -> str:                                  # receipt / probe / kit-module /
        if "/cua_devkit/" in "/" + rel: return "kit-module"           # authority-row / scratch

    refusals.append({"code": "heredoc-authored-file", "detail": hits})
    inline = [row for row in rows if row["class"] == "scratch-or-tool"]

**So the gate exists, and it is an audit, not an interlock.** It reads what happened and names the
acts that did not go through the kit; it does not stand in front of a call and refuse it. That is why
this session's writes were never challenged: nothing intercepts a write. The record catches them
afterwards — which it can only do while the ledger is intact, and mine is forked.

## The dual-signature half is separate, and it gates surfaces rather than writes

`popit-shell/tools/cua_devkit/surface.py` carries `admit()`: https plus two distinct trusted Ed25519
keys, with `surface-not-dual-signed`, `surface-one-key-signed-twice`, `surface-signer-untrusted` and
`surface-signature-invalid`. `Dispatch.call` runs `surface.guard(result)` on **every** call result —
so the dual signature is demanded for a **URL handed to a person**, not for a `write_file`. That is
why no document write ever asked to be signed, and it is a measured fact: the family's `_write_file`
body is byte-identical to the office's and contains no signature check.

The two halves the owner remembered are therefore both real and both located:

| remembered | actual | path | gates |
|---|---|---|---|
| a gate ensuring no work outside the devkit | `session_account.py` | `civilian-restore/probes/` | audits, after the fact |
| asking to dual sign calls into family projects | `surface.admit` | `popit-shell/tools/cua_devkit/surface.py` | surfaces (URLs) on every call result |

    python probes/record_devkit_gate.py --receipt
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

FINDING = {
    "schema": "popit.devkit-gate-finding/1",
    "question": ("whether a gate existed that required a dual signature before a call entered a "
                 "family project, and whether it was dropped when the PC restarted"),
    "answer": {
        "gate_exists": True,
        "name": "session_account",
        "path": "/home/alacrity/civilian-restore/probes/session_account.py",
        "lines": 230,
        "kind": "audit probe, not an interlock",
        "reads": "F:/Documents/popit-shell/runlogs/cua-devkit/ledger.jsonl",
        "refusal_codes": ["heredoc-authored-file", "kit-ledger-absent"],
        "classifications": ["receipt", "stage-input", "probe", "authority-row", "kit-module",
                            "scratch-or-tool", "doc", "other"],
        "what_it_does": ("derives the session's written files from disk with digests, classes them, "
                         "reads the kit ledger's rows by kind and authority, counts the Freebuff "
                         "databases for both projects, and names heredoc-authored files, inline shell "
                         "probes and external binaries"),
        "what_it_does_not_do": ("stand in front of a call and refuse it; nothing intercepts a write, "
                                "which is why this session's writes were never challenged"),
    },
    "dual_signature_half": {
        "where": "popit-shell/tools/cua_devkit/surface.py :: admit()",
        "gates": "a URL a person is handed, via surface.guard(result) on every Dispatch.call result",
        "codes": ["plaintext-loopback-surface", "plaintext-surface", "surface-not-dual-signed",
                  "surface-one-key-signed-twice", "surface-signer-untrusted",
                  "surface-signature-invalid"],
        "does_not_gate": "write_file — measured: the family's _write_file body is byte-identical to "
                         "the office's and carries no signature check",
    },
    "searches_that_failed_first": [
        {"searched": "a module named gater", "result": "none"},
        {"searched": "a service named gater", "result": "none; eight CUA services active"},
        {"searched": "work-outside-devkit in four repos", "result": "three AGENTS.md headers only"},
        {"searched": "the /opt/cua-driver tree", "result": "no devkit mention at all"},
        {"searched": "civilian-restore probes for devkit references",
         "result": "30 hits; session_account.py is the one that classifies"},
    ],
    "why_the_first_four_missed": ("a probe is named after what it measures, not after the owner's "
                                  "nickname for it; searching 'gater' could never find "
                                  "'session_account'"),
    "restart_hypothesis": ("not needed: the probe is present on the machine, readable and current. "
                           "What was lost was not the probe but the step of running it — and it "
                           "cannot run against a forked ledger"),
}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--receipt", action="store_true")
    args = parser.parse_args(argv[1:])

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    FINDING["digest"] = digest(FINDING)
    print(f"  gate:   {FINDING['answer']['path']}")
    print(f"  kind:   {FINDING['answer']['kind']}")
    print(f"  reads:  {FINDING['answer']['reads']}")
    print(f"  dual:   {FINDING['dual_signature_half']['where']}")
    print(f"  digest: {FINDING['digest']}")

    if args.receipt:
        ledger = Ledger(OWN)
        dispatch = Dispatch(OWN, ledger)
        dispatch.call("write_file", {"path": f"{BASE}/reports/devkit-gate-finding.json",
                                     "content": json.dumps(FINDING, indent=2) + "\n"})
        ledger.record("act", code="devkit-gate-finding", found=True,
                      path=FINDING["answer"]["path"], digest=FINDING["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'devkit-gate-finding.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
