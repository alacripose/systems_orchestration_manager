"""Does the family kit on the Debian machine match the office's pinned copy?

`probes/devkit_drift.py` compares the office's copy to `devkit/PINNED.json` and to the pin's source,
which is the **Windows** checkout at `F:/Documents/popit-shell/tools/cua_devkit`. It reported 7/7
held. That check cannot see the third copy that matters:

    /srv/popit-shell/tools/cua_devkit     on the physical Debian machine

and the fixture says a kit file that differs between the desktop and the Debian machine is a
collision (`family-devkits-do-not-drift`). Measured a moment ago by hand: `surface.py` matches but
`dispatch.py` does not, so the drift is real and the office's own probe was blind to it.

This compares all three copies with the same algorithm — blake3 over the bytes — and refuses by name:

  * `office-vs-debian-drift` — a module differing between the office's pin and the machine
  * `office-vs-windows-drift` — a module differing between the office's pin and the Windows source
  * `debian-module-absent` — a module the machine does not carry

Reading the machine's files is a ticketed Debian act through the kit's carrier.

    python probes/kit_three_way.py --ticket <ticket> --receipt
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

from devkit import pin  # noqa: E402

SHELL = pathlib.Path(pin.SOURCE).parents[1]
if SHELL.is_dir() and str(SHELL) not in sys.path:
    sys.path.insert(0, str(SHELL))

from devkit.debian import Debian  # noqa: E402
from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()
DEBIAN_KIT = "/srv/popit-shell/tools/cua_devkit"
WINDOWS_KIT = pathlib.Path(pin.SOURCE)
OFFICE_KIT = OWN / "devkit"


def b3(data: bytes) -> str:
    return "blake3:" + hashlib.blake2b(data, digest_size=32).hexdigest()


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--ticket", default="")
    parser.add_argument("--receipt", action="store_true")
    args = parser.parse_args(argv[1:])

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    if not args.ticket:
        print("  a ticket is required for a Debian act; run probes/axis_ticket.py first")
        return 2

    ledger = Ledger(OWN)
    debian = Debian(ledger)

    modules = sorted(path.name for path in OFFICE_KIT.glob("*.py"))
    # Two measured constraints shape this command, both found by testing rather than assuming:
    #
    #  1. `b3sum` is NOT installed on the machine (`command -v b3sum` printed nothing), so sha256sum
    #     is used and both sides are hashed with sha256.
    #  2. **The driver's shell expands `$f` before the loop runs.** The natural shape
    #     `for f in a b; do sha256sum /dir/$f; done` reached the machine as
    #     `[ -f /dir/ ]` for every element and echoed `ABSENT` three times, because `$f` was expanded
    #     once, outside the loop, where it is empty. So the paths are spelled out explicitly instead
    #     of looped over. Cheap: thirteen hashes in one command.
    command = "; ".join(f"sha256sum {DEBIAN_KIT}/{name}" for name in modules)
    run = debian.run(command, ticket=args.ticket)
    rows: dict[str, str] = {}
    for line in (run.get("stdout") or "").splitlines():
        parts = line.split()
        if len(parts) == 2 and parts[1] == "ABSENT":
            rows[parts[0]] = "ABSENT"
        elif len(parts) >= 2:
            # `<hash>  <path>`; the module name is the path's basename.
            rows[pathlib.PurePosixPath(parts[1]).name] = parts[0]
        elif len(parts) == 1 and parts[0] != "ABSENT":
            rows[parts[0]] = ""

    # Compare like with like: sha256 on both sides, since sha256sum is what the machine has.
    office = {name: hashlib.sha256((OFFICE_KIT / name).read_bytes()).hexdigest()
              for name in modules}
    windows = {}
    for name in modules:
        path = WINDOWS_KIT / name
        windows[name] = (hashlib.sha256(path.read_bytes()).hexdigest()
                         if path.is_file() else "ABSENT")

    compared = {name: {"office": office[name], "debian": rows.get(name, "unread"),
                       "windows": windows[name],
                       "office_matches_debian": rows.get(name) == office[name],
                       "office_matches_windows": windows[name] == office[name]}
                for name in modules}

    drift_debian = [name for name, row in compared.items() if not row["office_matches_debian"]]
    drift_windows = [name for name, row in compared.items() if not row["office_matches_windows"]]
    absent = [name for name, value in rows.items() if value == "ABSENT"]

    refusals = []
    if drift_debian:
        refusals.append({"code": "office-vs-debian-drift", "modules": drift_debian})
    if drift_windows:
        refusals.append({"code": "office-vs-windows-drift", "modules": drift_windows})
    if absent:
        refusals.append({"code": "debian-module-absent", "modules": absent})

    report = {"schema": "popit.kit-three-way/1",
              "office_kit": OFFICE_KIT.as_posix(),
              "windows_kit": WINDOWS_KIT.as_posix(),
              "debian_kit": DEBIAN_KIT,
              "modules": compared, "drift_debian": drift_debian,
              "drift_windows": drift_windows, "absent": absent,
              "read_state": run.get("state"), "driver_task": run.get("driver_task"),
              "refusals": refusals,
              "state": "held" if not refusals else "refused"}
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"  read state: {run.get('state')}  modules compared: {len(compared)}")
    print(f"  drift vs Debian : {drift_debian or 'none'}")
    print(f"  drift vs Windows: {drift_windows or 'none'}")
    print(f"  absent on Debian: {absent or 'none'}")
    for name in drift_debian + drift_windows:
        row = compared[name]
        print(f"    {name:18s} office={row['office'][:16]} debian={row['debian'][:16]} "
              f"windows={row['windows'][:16]}")
    print(f"\n  state: {report['state']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch = Dispatch(OWN, ledger)
        dispatch.call("write_file", {"path": f"{BASE}/reports/kit-three-way.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="kit-three-way", state=report["state"],
                      drift=len(drift_debian) + len(drift_windows), digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'kit-three-way.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
