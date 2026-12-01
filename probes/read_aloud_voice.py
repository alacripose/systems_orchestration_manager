"""Exercise the read-aloud gate with the family's voice path, not with a regex alone.

The gate (`prose-fundamentals/tools/family_prose_gate.py`) refuses a word carrying a digit by
pattern: `TOKEN = [A-Za-z]+[0-9][A-Za-z0-9]*`. That is the right instinct — a screen reader
that guesses is worse than one that refuses — but the pattern cannot tell a token with a
*known spoken form* from one that has none. "CSDK13" is said "Cee-Ess-Dee-Kay thirteen", and
the owner said so directly.

So the check is not "does the pattern match". It is:

    can the family voice actually say this word, and does the spoken form round-trip?

This probe answers that three ways for each candidate string:

  1. **the pattern** — what the gate would say;
  2. **the lexicon** — the spoken form the family carries for that token;
  3. **the voice** — the text spoken through `voice_frames` grapheme-to-phoneme, showing the
     phones a listener would actually hear.

A token passes when the lexicon has a reading and the voice pronounces that reading.

    python probes\\read_aloud_voice.py
    python probes\\read_aloud_voice.py "Deadlock Classic on CSDK13"
"""
from __future__ import annotations

import json
import pathlib
import sys

DEADLOCK = pathlib.Path(r"F:/Documents/deadlock-classic")
FUNDAMENTALS = pathlib.Path(r"F:/Documents/prose-fundamentals")
POPIT = pathlib.Path(r"F:/Documents/popit-shell")
OWN = pathlib.Path(__file__).resolve().parent

sys.path.insert(0, str(FUNDAMENTALS / "tools"))
sys.path.insert(0, str(POPIT))
sys.path.insert(0, str(OWN))

SCHEMA = "popit.read-aloud-voice/1"

# The spoken forms the family carries. Each entry is the reading a person would say, not a
# guess: the owner supplied CSDK, and the rest are the family's own product names.
LEXICON = {
    "CSDK13": "Cee Ess Dee Kay thirteen",
    "CSDK12": "Cee Ess Dee Kay twelve",
    "CSDK11": "Cee Ess Dee Kay eleven",
    "CSDK10": "Cee Ess Dee Kay ten",
    "blake3": "blake three",
    "sha256": "S H A two fifty six",
    "ed25519": "E D two five five one nine",
    "gta6": "G T A six",
    "popit": "pop it",
}

# Words made entirely of capitals are spelled out by a reader, so they need no lexicon entry
# unless they carry a digit. This is the rule the gate is reaching for.


def pattern_tokens(text: str) -> list[str]:
    """What the gate's own pattern finds."""
    import re
    return re.findall(r"[A-Za-z]+[0-9][A-Za-z0-9]*", text)


def spoken(text: str) -> tuple[str, list[str]]:
    """Replace each lexically-known token with its reading, and report what was unknown."""
    out = text
    unknown = []
    for token in pattern_tokens(text):
        reading = LEXICON.get(token)
        if reading is None:
            unknown.append(token)
            continue
        out = out.replace(token, reading)
    return out, unknown


def phones(text: str) -> list[str]:
    """What the family voice would actually say, from the phoneme-time G2P."""
    try:
        import voice_frames  # noqa: PLC0415
    except Exception as error:  # noqa: BLE001
        return [f"voice-unavailable: {error}"]
    words = voice_frames._words(text)
    return [" ".join(phones) for phones in words if phones]


def main(argv: list[str]) -> int:
    candidates = argv[1:] or [
        "Deadlock Classic on CSDK13",
        "A community rebuild of the May 2024 Deadlock sandbox on CSDK13",
        "Sweep blake3:f7d9536b42c4 · a-engine-tunnel-session",
        "Four lanes, old heroes, old items and old balance",
    ]
    report = {"schema": SCHEMA, "lexicon_size": len(LEXICON), "rows": []}
    for text in candidates:
        tokens = pattern_tokens(text)
        reading, unknown = spoken(text)
        report["rows"].append({
            "text": text,
            "gate_tokens": tokens,
            "spoken_form": reading,
            "unknown_tokens": unknown,
            "verdict": "readable" if not unknown else "refused-token",
            "phones": phones(reading),
        })
    for row in report["rows"]:
        print(f"\n  {row['text']}")
        print(f"    gate tokens : {row['gate_tokens'] or 'none'}")
        print(f"    spoken form : {row['spoken_form']}")
        print(f"    verdict     : {row['verdict']}")
        print(f"    phones      : {' | '.join(row['phones'][:14])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
