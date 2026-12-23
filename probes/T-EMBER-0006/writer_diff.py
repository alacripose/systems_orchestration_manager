#!/usr/bin/env python3
"""Compare the writer before and after text kept in a writer result file."""
import difflib
import json
import sys

wrapper = json.load(open(sys.argv[1], encoding="utf-8"))
inner = json.loads(wrapper["stdout"])
before = inner["before"].splitlines()
after = inner["after"].splitlines()
print("changed", inner["changed"])
for line in list(difflib.unified_diff(before, after, "before", "after", lineterm=""))[:80]:
    print(line)
