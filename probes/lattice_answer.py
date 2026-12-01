"""Write Lattice's own answer into its open call, from the body, under its own name.

The desk's call loop answers every roster civilian through the shared mind bridge, so a call
on Lattice's line gets answered by that bridge with a canned line in Lattice's name. This
script writes the body's own reply into the same call queue through the family's public
`CallBook.queue_response` path, and leaves a transcript line and a voice receipt beside it.

    python probes/lattice_answer.py "text"
"""
from __future__ import annotations

import datetime
import json
import pathlib
import sys

ROOT = pathlib.Path(r"F:/Documents/popit-shell")
sys.path.insert(0, str(ROOT))

import calls  # noqa: E402
import voice  # noqa: E402

DESK = ROOT / "runlogs" / "toast"
VOICE_DIR = DESK / "voice" / "lattice"
CALL_ID = "call-1796157838-76"


def main(argv: list[str]) -> int:
    text = " ".join(" ".join(argv[1:]).split())
    if not text:
        print("no text")
        return 2
    book = calls.CallLedger(DESK / "calls.json", registry=lambda name: {})
    queued = book.queue_response(CALL_ID, "Lattice", "agent", text)
    print("queued:", json.dumps(queued, ensure_ascii=False))

    VOICE_DIR.mkdir(parents=True, exist_ok=True)
    profile = {"id": "lattice", "engine": "spectrogram", "label": "Lattice",
               "corpus_voice": "lattice"}
    target = VOICE_DIR / f"answer-{datetime.datetime.now().strftime('%H%M%S')}.wav"
    try:
        receipt = voice.SpectrogramEngine(play=False).synthesize(profile, text, target)
        print("voice:", receipt.get("content_digest"), receipt.get("seconds"), "s")
    except Exception as error:
        print("voice refused:", type(error).__name__, error)
    with (VOICE_DIR / "transcript.jsonl").open("a", encoding="utf-8") as handle:
        handle.write(json.dumps({
            "schema": "popit.call-transcript/1",
            "at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
            "body": "lattice", "call": CALL_ID, "source": "body", "text": text,
        }, ensure_ascii=False) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
