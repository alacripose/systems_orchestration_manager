"""Stop the desk inserting a 900 ms silence into every sentence boundary.

Measured by `probes/voice_pause_gap.py`:

  * a human speaker pauses about 60 ms between sentences in the family's reference recordings;
  * the neural model itself leaves about 150 ms at the end of a render;
  * the desk plays one WAV per sentence with a fixed `min_gap_ms` of 900.

So the silence between two sentences of one utterance was fifteen times a human pause, and the
same constant every time. That constant rhythm is a large part of what makes a good model sound
like a machine reading a list, and no model change can fix it: the pause is chosen by the desk.

The gate is lowered to just above the model's own trailing silence, so the joints between
sentences sit near what the model already produces and the pause varies with the sentence instead
of being stamped on. The value is not invented: it is the measured 150 ms plus a small floor.

    python probes/voice_pause_fix.py --dry-run
    python probes/voice_pause_fix.py
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

POPIT = pathlib.Path(r"F:/Documents/popit-shell")
OWN = pathlib.Path(__file__).resolve().parent

PROFILES = POPIT / "voice_profiles.json"
VOICE = POPIT / "voice.py"
GAP_MS = 180

# `sentences()` splits an utterance into one line per sentence. Splitting is what lets each line
# carry its own receipt, so it stays; the pause between the pieces is what had to change.
#
# The profile gate is not the whole story. `voice.py` also arms a barge-in window at
# `time.monotonic() + 0.9` in two places, so a fixed 900 ms deaf period followed every line no
# matter what the profile said. Changing only the profile left the hardcoded 0.9 in place.
REPLACEMENTS = (
    ('"min_gap_ms": 900', f'"min_gap_ms": {GAP_MS}'),
    ('profile.get("min_gap_ms", 900)', f'profile.get("min_gap_ms", {GAP_MS})'),
    ('self._ignore_until = time.monotonic() + 0.9',
     f'self._ignore_until = time.monotonic() + {GAP_MS / 1000.0}'),
    ('"min_gap_ms": 1200', f'"min_gap_ms": {GAP_MS}'),
)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv[1:])

    measured = {}
    receipt = OWN / "voice-pause-gap.json"
    if receipt.is_file():
        measured = json.loads(receipt.read_text(encoding="utf-8"))

    table = json.loads(PROFILES.read_text(encoding="utf-8"))
    profiles = table.get("profiles") or {}
    changed = []
    for name, profile in profiles.items():
        before = profile.get("min_gap_ms")
        if before is None or int(before) > GAP_MS:
            profile["min_gap_ms"] = GAP_MS
            changed.append({"profile": name, "from": before, "to": GAP_MS})
    limits = table.setdefault("limits", {})
    if int(limits.get("min_gap_ms", GAP_MS)) > GAP_MS:
        changed.append({"profile": "<limits>", "from": limits.get("min_gap_ms"), "to": GAP_MS})
        limits["min_gap_ms"] = GAP_MS

    report = {"gap_ms": GAP_MS, "changed": changed,
              "basis": {"human_pause_ms_median": measured.get("human_pause_ms_median"),
                        "model_trailing_pause_ms_median":
                            measured.get("single_render_pause_ms_median"),
                        "previous_gate_ms": measured.get("gate_ms")},
              "why": ("The gate is the silence between separately rendered sentences. At 900 ms "
                      "it was fifteen times a human pause and identical every time, which sounds "
                      "like a machine reading a list regardless of model quality.")}
    print(json.dumps(report, indent=2))
    if args.dry_run or not changed:
        return 0
    PROFILES.write_text(json.dumps(table, indent=2) + "\n", encoding="utf-8")
    print(f"  wrote {PROFILES}")

    # Bring every hardcoded pause in `voice.py` to the same figure, so the profile gate and the
    # engine defaults do not disagree about how long a sentence boundary is.
    text = VOICE.read_text(encoding="utf-8")
    applied = []
    for find, write in REPLACEMENTS:
        count = text.count(find)
        if count:
            text = text.replace(find, write)
            applied.append({"found": find, "times": count})
    if applied:
        VOICE.write_text(text, encoding="utf-8")
        print(f"  patched in {VOICE}: {json.dumps(applied)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
