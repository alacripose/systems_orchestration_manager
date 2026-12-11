"""Split the Debian register into block and non-block findings, with a quote for each rule."""
from __future__ import annotations

import importlib.util
import pathlib
import re
from collections import Counter

FUND = pathlib.Path("F:/Documents/prose-fundamentals")
GATE = FUND / "tools" / "family_prose_gate.py"
WORK = pathlib.Path("F:/Documents/systems_orchestration_manager/projects/prose-audit/debian-fixture")
FULL = WORK / "debian-popit-shell.md"
lines = FULL.read_text(encoding="utf-8").splitlines()
begin = next(i for i, line in enumerate(lines) if "family-permanent-fixture:begin" in line)
end = next(i for i, line in enumerate(lines) if "family-permanent-fixture:end" in line)

spec = importlib.util.spec_from_file_location("family_prose_gate", GATE)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def quote(hit, source):
    rule, needle = hit["rule"], hit["text"]
    line = source[hit["line"] - 1] if 0 < hit["line"] <= len(source) else ""
    if rule.startswith("sentence-budget"):
        return hit["text"]
    if rule.startswith("paragraph-budget"):
        return line[:300]
    if rule.startswith("no-dash"):
        needle = "\u2014" if "\u2014" in line else "\u2013"
    elif rule.startswith("no-semicolon"):
        needle = ";"
    elif rule.startswith("word: "):
        needle = rule.split(": ", 1)[1]
    elif rule.startswith("read-aloud: "):
        needle = rule.split(": ", 1)[1]
    for sentence in re.split(r"(?<=[.!?])\s+", line):
        if needle.lower() in sentence.lower():
            return sentence.strip()[:340]
    return line.strip()[:340]


full_hits, full_seen = module.scan([FULL])
block_file = WORK / "block-only.md"
block_file.write_text("\n".join(lines[begin:end + 1]) + "\n", encoding="utf-8", newline="\n")
block_hits, block_seen = module.scan([block_file])
kept = lines[:begin] + [""] * (end - begin + 1) + lines[end + 1:]
without_file = WORK / "without-block.md"
without_file.write_text("\n".join(kept) + "\n", encoding="utf-8", newline="\n")
without_hits, without_seen = module.scan([without_file])

full_counts = Counter(hit["rule"] for hit in full_hits)
block_counts = Counter(hit["rule"] for hit in block_hits)
without_counts = Counter(hit["rule"] for hit in without_hits)
print(f"full strings={full_seen} findings={len(full_hits)}")
print(f"block strings={block_seen} findings={len(block_hits)} lines {begin + 1}-{end + 1}")
print(f"without block strings={without_seen} findings={len(without_hits)}")

print("TEN LARGEST, FULL REGISTER")
for rule, count in full_counts.most_common(10):
    hit = next(item for item in full_hits if item["rule"] == rule)
    where = (f"block line {hit['line'] - begin} (file {hit['line']})"
             if begin < hit["line"] <= end else f"outside block, file line {hit['line']}")
    print(f"{count:3d}  {rule}  {where}")
    print(f"     {quote(hit, lines)}")

print("TEN LARGEST IN THE BLOCK")
for rule, count in block_counts.most_common(10):
    hit = next(item for item in block_hits if item["rule"] == rule)
    print(f"{count:3d}  {rule}  block line {hit['line']} (file {hit['line'] + begin})")
    print(f"     {quote(hit, lines[begin:end + 1])}")

print("AFTER THE BLOCK IS EXEMPTED")
for rule, count in without_counts.most_common():
    print(f"{count:3d}  {rule}")
if not without_hits:
    print("  (none)")
