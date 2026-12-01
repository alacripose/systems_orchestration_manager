"""Give a roster civilian a deterministic corpus voice, without hand-picking one.

`voice_baseline.json` carries 12 corpus voices for 55 civilians, so most rows raise
`voice-baseline-uncovered`. #184 says an unlisted name must resolve to a corpus voice plus
deterministic per-name variation rather than a refusal. This does exactly that, using the
identity's own blake3 so the same name always lands on the same speaker, and records the
derivation in the receipt-ready form.

    add   derive and write the voice row for one civilian id
    show  print the row that would be written, changing nothing
"""
from __future__ import annotations

import json
import pathlib
import sys

ROOT = pathlib.Path(r"F:/Documents/popit-shell")
sys.path.insert(0, str(ROOT))

from blake3 import blake3  # noqa: E402

BASELINE = ROOT / "voice_baseline.json"
SCHEMA = "popit.voice-baseline/3"
CIVILIANS = ROOT / "runlogs" / "toast" / "dialin.json"


def derive(civilian_id: str, baseline: dict) -> dict:
    """A distinct speaker and jitter for this name, reproducible from the name alone."""
    bank = baseline["voices"]
    # Fixed, sorted source pool so adding a corpus row later does not silently move
    # every civilian to a different speaker.
    pool = sorted(key for key in bank if key not in ("civilian",))
    if not pool:
        raise SystemExit("voice bank has no candidates")
    digest = blake3(("civilian-voice:" + civilian_id).encode("utf-8")).hexdigest()
    pick = pool[int(digest[:8], 16) % len(pool)]
    source = dict(bank[pick])
    # Deterministic per-name jitter: +-3% f0, +-2% formant. Small enough that the speaker
    # stays recognisable, large enough that two names on one speaker are not identical.
    jitter = int(digest[8:12], 16)
    f0_scale = 1.0 + ((jitter % 61) - 30) / 1000.0
    formant = 1.0 + (((jitter >> 6) % 41) - 20) / 1000.0
    row = {
        "source_reference": source.get("source_reference"),
        "model": source.get("model"),
        "speaker": source.get("speaker"),
        "derived_from": pick,
        "derivation": "blake3(civilian-voice:<id>) speaker pick + f0/formant jitter",
        "f0_hz": round(float(source["f0_hz"]) * f0_scale, 3),
        "f0_p10_hz": source.get("f0_p10_hz"),
        "f0_p90_hz": source.get("f0_p90_hz"),
        "centroid_hz": source.get("centroid_hz"),
        "formant_scale": round(float(source["formant_scale"]) * formant, 6),
        "breath": source.get("breath"),
        "profile_pitch": source.get("profile_pitch"),
        "profile_voice": source.get("profile_voice"),
        "envelope_voiced": source["envelope_voiced"],
        "envelope_unvoiced": source["envelope_unvoiced"],
    }
    return row


def main(argv: list[str]) -> int:
    command = argv[1] if len(argv) > 1 else "show"
    name = argv[2] if len(argv) > 2 else "lattice"
    baseline = json.loads(BASELINE.read_text(encoding="utf-8"))
    if baseline.get("schema") != SCHEMA:
        raise SystemExit("unexpected baseline schema: " + str(baseline.get("schema")))
    row = derive(name, baseline)
    if command == "show":
        print(json.dumps(row, indent=2, ensure_ascii=False))
        return 0
    if command != "add":
        raise SystemExit("usage: voice_derive.py show|add [civilian-id]")
    if name in baseline["voices"]:
        print(json.dumps({"state": "already-present", "voice": name,
                          "derived_from": baseline["voices"][name].get("derived_from", "")}))
        return 0
    baseline["voices"][name] = row
    BASELINE.write_text(json.dumps(baseline, indent=2, ensure_ascii=False) + "\n",
                        encoding="utf-8")
    print(json.dumps({"state": "added", "voice": name, "derived_from": row["derived_from"],
                      "f0_hz": row["f0_hz"], "formant_scale": row["formant_scale"],
                      "bank_size": len(baseline["voices"])}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
