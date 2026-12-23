#!/usr/bin/env python3
"""Copy one prose document into the T-EMBER-0006 gate folder."""
import pathlib
import shutil
import sys

source, dest = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
dest.parent.mkdir(parents=True, exist_ok=True)
shutil.copyfile(source, dest)
print("copied", source.name, "to", dest.name, dest.stat().st_size)
