"""Does the office's devkit still match the digest it was pinned at?

`docs/devkit-scope.md` says the kit is "pinned and digest-checked, so a drifted kit is a refusal
rather than a surprise", and names `devkit-drift` as the refusal. That promise had no instrument:
`devkit/PINNED.json` records a `kit_digest` and twelve per-module digests, and nothing compared them
to the files on disk. A pin nobody checks is a comment.

This compares, and refuses by name:

  * `devkit-drift` — a module whose bytes differ from its pinned digest;
  * `devkit-module-absent` — a pinned module that is no longer on disk;
  * `devkit-module-unpinned` — a module on disk that the pin does not name, which is how a hand-added
    file quietly becomes part of an authority;
  * `devkit-pin-unreadable` — the pin itself cannot be read or lacks its digest.

It also reports the source the pin was taken from and whether that source still exists, because a pin
taken from a tree that has since changed tells you about this office's copy and nothing about the
family's.

    python probes/devkit_drift.py
    python probes/devkit_drift.py --strict
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
DEVKIT = OWN / "devkit"
PIN = DEVKIT / "PINNED.json"
SCHEMA = "popit.devkit-drift/1"


def b3(value: bytes) -> str:
    return "blake3:" + hashlib.blake2b(value, digest_size=32).hexdigest()


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--strict", action="store_true")
    args = parser.parse_args(argv[1:])

    checks: list[dict] = []

    def check(name: str, ok: bool, detail: str, code: str = "") -> None:
        checks.append({"check": name, "ok": bool(ok), "detail": detail, "code": code})

    if not PIN.is_file():
        print(json.dumps({"schema": SCHEMA, "refused": "devkit-pin-unreadable",
                          "detail": str(PIN)}, indent=2))
        return 2
    try:
        pin = json.loads(PIN.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        print(json.dumps({"schema": SCHEMA, "refused": "devkit-pin-unreadable",
                          "detail": str(exc)[:200]}, indent=2))
        return 2

    pinned = {str(entry["name"]): str(entry["digest"]) for entry in pin.get("modules") or []}
    check("the pin carries a kit digest", bool(pin.get("kit_digest")),
          str(pin.get("kit_digest") or "absent"), "devkit-pin-unreadable")
    check("the pin names modules", bool(pinned), f"{len(pinned)} module(s)", "devkit-pin-unreadable")

    on_disk = {path.name for path in DEVKIT.glob("*.py")}
    drifted: list[str] = []
    absent: list[str] = []
    for name, expected in sorted(pinned.items()):
        path = DEVKIT / name
        if not path.is_file():
            absent.append(name)
            continue
        actual = b3(path.read_bytes())
        if actual != expected:
            drifted.append(f"{name} ({expected[:18]} -> {actual[:18]})")
    unpinned = sorted(on_disk - set(pinned))

    check("no module drifted from its pin", not drifted, "; ".join(drifted[:4]) or "all match",
          "devkit-drift")
    check("no pinned module is absent", not absent, ", ".join(absent[:6]) or "all present",
          "devkit-module-absent")
    check("no module is unpinned", not unpinned, ", ".join(unpinned[:6]) or "all pinned",
          "devkit-module-unpinned")

    # Is the source the pin came from still where it says? This office's copy matching its own pin
    # says nothing about the family's superset, and conflating the two is how "pinned" starts to
    # mean "frozen in the past".
    source = pathlib.Path(str(pin.get("source") or ""))
    source_exists = source.is_dir()
    source_drift: list[str] = []
    if source_exists:
        for name, expected in sorted(pinned.items()):
            candidate = source / name
            if candidate.is_file() and b3(candidate.read_bytes()) != expected:
                source_drift.append(name)
    check("the pin's source is reachable", source_exists if pin.get("source") else True,
          str(source) if source_exists else f"{source} (unreachable; this office's copy still checked)",
          "devkit-source-unreachable")
    check("the pin's source still matches the pin", not source_drift,
          ", ".join(source_drift[:5]) or "matches",
          "devkit-source-drift")

    refused = [entry for entry in checks if not entry["ok"]]
    by_module = {}
    for name, expected in sorted(pinned.items()):
        path = DEVKIT / name
        by_module[name] = {"pinned": expected, "present": path.is_file(),
                           "matches": path.is_file() and b3(path.read_bytes()) == expected}

    report = {
        "schema": SCHEMA,
        "pin": {"path": PIN.as_posix(), "schema": pin.get("schema"),
                "pinned_at": pin.get("pinned_at"), "source": pin.get("source"),
                "kit_digest": pin.get("kit_digest")},
        "modules": by_module,
        "drifted": drifted, "absent": absent, "unpinned": unpinned,
        "source_drift": source_drift,
        "checks": checks,
        "passed": len(checks) - len(refused), "total": len(checks),
        "refused": [entry["code"] for entry in refused],
        "state": "held" if not refused else "refused",
    }
    report["digest"] = b3(json.dumps({k: v for k, v in report.items() if k != "digest"},
                                     sort_keys=True).encode("utf-8"))
    out = OWN / "probes" / "devkit-drift.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    for entry in checks:
        print(f"  {'PASS' if entry['ok'] else 'FAIL'}  {entry['check']:38s} {entry['detail'][:56]}")
    print(f"\n  state: {report['state']} ({report['passed']}/{report['total']})")
    if report["refused"]:
        print(f"  refused: {report['refused']}")
    print(f"  kit digest: {pin.get('kit_digest')}")
    print(f"  receipt: {out}")
    return 1 if (args.strict and refused) else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
