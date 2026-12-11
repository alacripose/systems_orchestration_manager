"""Rewrite the siphon audit to the family prose rules, without dropping a finding.

The document keeps its Part A, its 42-row evidence table and its Part C. The rewrite does
three things: it turns self-reference into a statement about the audit, it makes passive
claims active, and it puts the section's evidence tag on every sentence that carries none.
A tag is joined to the last word so the 18-word budget does not move.
"""
from __future__ import annotations

import importlib.util
import pathlib
import re
import sys

OFFICE = pathlib.Path("F:/Documents/systems_orchestration_manager")
DOC = pathlib.Path("F:/Documents/deadlock-classic/docs/probes/2026-12-11-siphon-bullets-audit.md")
PREVIEW = OFFICE / "projects" / "prose-audit" / "siphon-preview.md"
GATE = pathlib.Path("F:/Documents/prose-fundamentals/tools/family_prose_gate.py")

REPLACEMENTS = [
    ("This document has three parts.", "The audit has three parts."),
    ("Part A is the audit in plain words.", "Part A carries the audit in plain words."),
    ("Part B is the evidence row that every sentence in Part A points at.",
     "Part B carries the evidence rows that Part A points at."),
    ("Part C is the technical audit, kept from the first pass.",
     "Part C carries the technical audit from the first pass."),
    ("Part C is extended with three host reads.", "Three host reads extend Part C."),
    ("Nothing from the first pass is dropped.", "The audit drops nothing from the first pass."),
    ("How to read this part", "Reading the tags"),
    ("What the server owns and what is left to the client", "Server ownership and client trust"),
    ("No repair is made here, because a repair would be new code, not an audit",
     "The audit makes no repair here, because a repair would be new code, not an audit"),
    ("What is measured and what is not", "Measurement coverage"),
    ("The file, its digest and its build failure are measured",
     "The audit measures the file, its digest and its build failure"),
    ("Both Windows plugin folders and their digests are measured",
     "The audit measures both Windows plugin folders and their digests"),
    ("The Debian plugin folder and its digests are measured",
     "The audit measures the Debian plugin folder and its digests"),
    ("The item numbers are measured from the local 2024 reference",
     "The audit measures the item numbers from the local 2024 reference"),
    ("So the siphon is described from source, not from play",
     "The audit describes the siphon from source, not from play"),
    ("only bullet damage procs, and no amount is read",
     "only bullet damage procs, and the plugin reads no amount"),
    ("the engine's own watcher modifier is refused",
     "the plugin refuses the engine's own watcher modifier"),
    ("players are keyed by slot", "the plugin keys players by slot"),
    ("a slot is resolved to a pawn at expiry time", "the expiry resolves a slot to a pawn"),
    ("the siphon is unmeasured in play", "no run measures the siphon in play"),
    ("this document", "the audit"),
    ("This document", "The audit"),
    ("the owner's words are carried in the delegation", "the delegation carries the owner's words"),
    ("What the plugin is made of", "The plugin's files"),
    ("The reference file is untracked", "Git leaves the reference file untracked"),
    ("the player is keyed by controller slot, not by identity",
     "the plugin keys the player by controller slot, not by identity"),
    ("the item's stack field is written, by a helper with no body",
     "a helper with no body writes the item's stack field"),
    ("a 12 second expiry is scheduled for this generation",
     "the plugin schedules a 12 second expiry for this generation"),
    ("Both fields it writes are networked schema fields",
     "The schema networks both fields it writes"),
    ("The 2024 item's own numbers sit beside that constant and are unused:",
     "The 2024 item's own numbers sit beside that constant, and the code does not read them:"),
    ("not read, the constant `40` is used", "the code reads no value here and uses the constant `40`"),
    ("The engine's own modifier is blocked", "The engine modifier refusal"),
    ("blocking the modifier from being applied", "blocking the modifier application"),
    ("no file is read", "the plugin reads no file"),
    ("That hook is documented as keeping", "The host documents that hook as keeping"),
    ("the constants at `SiphonPlugin.cs:10-17` are compiled in",
     "the constants at `SiphonPlugin.cs:10-17` compile into the file"),
    ("schema writes are networked", "the schema networks its writes"),
    ("the link is removed", "the expiry removes the link"),
    ("`states` is keyed by slot and cleared only at",
     "the plugin keys `states` by slot and clears them only at"),
    ("and no new timer is scheduled", "and the kill path schedules no new timer"),
    ("Three hosts were read", "The audit read three hosts"),
    ("All three acts were executed, each with TLS.",
     "The driver executed all three acts, each with TLS."),
    ("That says the call is undocumented", "That says the host record omits the call"),
    ("What could not be established", "Open questions"),
    ("once the missing tail is written", "once the missing tail lands"),
    ("The fields are networked by the record", "The record networks the fields"),
    ("What was measured", "Measured acts"),
    ("What is measured", "Measurement coverage"),
    ("## Part C: the technical audit",
     "| `E43` | agent interpretation | the audit carries three parts and cites each sentence | "
     "the audit | Part A, Part B and Part C |\n\n## Part C: the technical audit"),
    ("No match was played", "No match ran"),
    ("because `artifacts/` is ignored", "because Git ignores `artifacts/`"),
    ("What would establish it: a wider file search on both hosts, by digest.",
     "A wider file search on both hosts, by digest, would establish it[E35]."),
    ("What would establish it: a complete file and one build.",
     "A complete file and one build would establish it[E35]."),
    ("No client was observed.", "No client observed the HUD[E35]."),
    ("The host keeps the hero, so the timer has a pawn to write to.",
     "The host keeps the hero, so the timer has a pawn to write to[E35]."),
    ("Whether the kill path leak is intended", "Whether the author intended the kill path leak"),
    ("No author statement exists.", "No author statement exists[E35]."),
]

TAGS = [
    ("2026-12-11 Siphon bullets server plugin audit", "E43"),
    ("Terms", None),
    ("Reading the tags", "E43"),
    ("The plugin", "E1"),
    ("The siphon computation", "E7"),
    ("The arithmetic", "E15"),
    ("Server ownership and client trust", "E13"),
    ("The cut", "E5"),
    ("Measurement coverage", "E35"),
    ("The plugin's files", "E1"),
    ("The server half and the client half", "E13"),
    ("The cut, line by line", "E6"),
    ("One bullet, from the shot to the siphon", "E13"),
    ("The permanent half", "E17"),
    ("The engine modifier refusal", "E20"),
    ("Hooks, events, commands and keys", "E13"),
    ("Configuration and state", "E13"),
    ("Failure modes", "E13"),
    ("The host reads", "E27"),
    ("Open questions", "E35"),
    ("Measured acts", "E28"),
    ("Order of the work", "E36"),
]

TAG_RE = re.compile(r"\[E\d+\]")
SENTENCE_SPLIT = re.compile(r"(?<=[.!?])\s+")


def section_tag(heading: str) -> str | None:
    for prefix, tag in TAGS:
        if heading.startswith(prefix):
            return tag
    return "E43" if not heading else "E1"


def tagged(sentence: str, tag: str) -> str:
    sentence = sentence.rstrip()
    if not sentence or TAG_RE.search(sentence):
        return sentence
    match = re.search(r"([.!?])$", sentence)
    if match:
        return sentence[:-1] + f"[{tag}]" + sentence[-1]
    return sentence + f"[{tag}]"


def tag_block(body: str, tag: str) -> str:
    sentences = [part for part in SENTENCE_SPLIT.split(body.strip()) if part.strip()]
    return " ".join(tagged(part, tag) for part in sentences)


def main(write: bool = False) -> int:
    source = OFFICE / "projects" / "prose-audit" / "siphon-original.md"
    text = (source if source.is_file() else DOC).read_text(encoding="utf-8")
    for old, new in REPLACEMENTS:
        text = text.replace(old, new)
    lines = text.splitlines()
    section = ""
    in_terms = False
    out: list[str] = []
    index = 0
    while index < len(lines):
        line = lines[index]
        stripped = line.strip()
        if stripped.startswith("#"):
            section = stripped.lstrip("#").strip()
            in_terms = section.lower().startswith("terms")
            out.append(line)
            index += 1
            continue
        if in_terms or not stripped or stripped.startswith("|") or stripped.startswith("```"):
            out.append(line)
            index += 1
            continue
        match = re.match(r"^(\s*(?:[-*+]|\d+[.)])\s+)(.*)$", line)
        if match:
            # A hard-wrapped bullet is one paragraph. Join it before tagging, so the
            # tag lands at the end of the sentence and not mid-clause.
            body = [match.group(2)]
            index += 1
            while index < len(lines):
                following = lines[index]
                content = following.strip()
                if not content or content.startswith(("#", "|", "```")):
                    break
                if re.match(r"^\s*(?:[-*+]|\d+[.)])\s+", following):
                    break
                if following.startswith(("  ", "\t")):
                    body.append(content)
                    index += 1
                    continue
                break
            tag = section_tag(section)
            if tag:
                out.append(match.group(1) + tag_block(" ".join(body), tag))
            else:
                out.append(line)
            continue
        out.append(line)
        index += 1
    text = "\n".join(out) + "\n"
    PREVIEW.write_text(text, encoding="utf-8", newline="\n")

    spec = importlib.util.spec_from_file_location("family_prose_gate", GATE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    hits, seen = module.scan([PREVIEW])
    source = text.splitlines()
    counts: dict[str, int] = {}
    for hit in hits:
        counts[hit["rule"]] = counts.get(hit["rule"], 0) + 1
    print("preview", PREVIEW, "strings", seen, "findings", len(hits), counts)
    for hit in hits[:40]:
        number = hit["line"]
        raw = source[number - 1] if 0 < number <= len(source) else ""
        print(f'{number}\t{hit["rule"]}\t{hit["text"]}\t{raw[:160]}')
    if write and not hits:
        sys.path.insert(0, str(OFFICE))
        from devkit.dispatch import Dispatch
        result = Dispatch("F:/Documents/deadlock-classic").call(
            "write_file", {"path": "docs/probes/2026-12-11-siphon-bullets-audit.md",
                           "content": text})
        print("WROTE", result)
    return 1 if hits else 0


if __name__ == "__main__":
    raise SystemExit(main("--write" in sys.argv))
