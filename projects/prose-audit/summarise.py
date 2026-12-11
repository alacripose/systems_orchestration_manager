"""Print the audit matrix from run-gates.json, including the file-level result per planted case."""
from __future__ import annotations

import json
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
report = json.loads((HERE / "run-gates.json").read_text(encoding="utf-8"))
siphon = pathlib.Path(report["files"]["siphon_audit"])


def blocks(path: pathlib.Path) -> list[str]:
    """A paragraph as a blank-line-separated block, with list markers and hard wraps joined."""
    text = path.read_text(encoding="utf-8")
    text = re.sub(r"(?s)```.*?```", " ", text)
    paragraphs = []
    for block in re.split(r"\n\s*\n", text):
        lines = []
        for line in block.splitlines():
            line = re.sub(r"^\s*(?:#{1,6}|[-*+]|\d+[.)])\s+", "", line)
            line = line.replace("**", "").replace("__", "")
            line = re.sub(r"`[^`]*`", "code", line)
            if line.strip() and not line.lstrip().startswith("|"):
                lines.append(line.strip())
        joined = " ".join(lines).strip()
        if joined:
            paragraphs.append(joined)
    sentences = []
    for paragraph in paragraphs:
        for sentence in re.split(r"(?<=[.!?])\s+", paragraph):
            clean = " ".join(sentence.split())
            if clean:
                sentences.append(clean)
    return sentences


sentences = blocks(siphon)
sentences.sort(key=lambda row: -len(row.split()))
print("siphon paragraphs-as-blocks, longest sentences:")
for sentence in sentences[:8]:
    print(f"  {len(sentence.split()):3d}  {sentence[:140]}")
print()
print(f"{'planted case':<26}{'scan_file':<46}{'check_text':<34}{'classic gate'}")
for name, row in report["planted"].items():
    print(f"{name:<26}{str(row['fundamentals_scan_file']):<46}"
          f"{str(row['fundamentals_check_text']):<34}{row['classic_prose_gate']}")
print()
print("siphon under project gates:", {k: v for k, v in report["siphon_under_project_gates"].items()
                                        if k.endswith("findings") or k.startswith("siphon_in")})
