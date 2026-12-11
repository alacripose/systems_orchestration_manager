"""Compute the fixture block digest with the family's own algorithm, for each register.

The algorithm is the one in systems_orchestration_manager/probes/fix_all_header_digests.py:
BLAKE3 over the text from the begin marker to the end marker inclusive, with the block's
own `Header digest` line replaced by the fixed placeholder so it cannot contain itself.
"""
from __future__ import annotations

import hashlib
import pathlib
import re

BEGIN = "**family-permanent-fixture:begin**"
END = "**family-permanent-fixture:end**"
DIGEST_LINE = re.compile(r"^\*\*Header digest:\*\* `blake3:([0-9a-f]{64})`\s*$", re.M)
PLACEHOLDER = "**Header digest:**"

path = pathlib.Path("F:/Documents/systems_orchestration_manager/projects/prose-audit/debian-fixture/debian-popit-shell.md")
text = path.read_text(encoding="utf-8")
start = text.find(BEGIN)
end = text.find(END)
end += len(END)
block = text[start:end]
stated = DIGEST_LINE.search(block)
payload = DIGEST_LINE.sub(PLACEHOLDER, block)
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from blake3_pure import blake3  # noqa: E402
computed = "blake3:" + blake3(payload.encode("utf-8")).hexdigest()
print("block bytes", len(block.encode("utf-8")))
print("stated", "blake3:" + stated.group(1) if stated else None)
print("computed", computed)
print("match", bool(stated and computed == "blake3:" + stated.group(1)))
print("sha256 block", hashlib.sha256(block.encode("utf-8")).hexdigest())
