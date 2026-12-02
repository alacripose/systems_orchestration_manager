"""Prove the loop command the three-way probe builds actually reaches bash intact."""

import pathlib
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

from devkit import pin  # noqa: E402

sys.path.insert(0, str(pathlib.Path(pin.SOURCE).parents[1]))

from devkit.debian import Debian  # noqa: E402

DEBIAN_KIT = "/srv/popit-shell/tools/cua_devkit"
modules = ["__init__.py", "dispatch.py", "surface.py"]

command = ("for f in " + " ".join(modules) + "; do "
           f"if [ -f {DEBIAN_KIT}/$f ]; then "
           f"sha256sum {DEBIAN_KIT}/$f; else echo \"$f ABSENT\"; fi; done")

print("COMMAND SENT:")
print(command)
print()

debian = Debian()
run = debian.run(command, ticket="desktop-cua-node:ticket:6843")
print(f"state={run.get('state')} exit={run.get('exit')}")
print("STDOUT:")
print(run.get("stdout") or "")
print("STDERR:")
print(run.get("stderr") or "")
