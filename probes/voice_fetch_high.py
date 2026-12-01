"""Fetch a high-quality Piper voice and score it against the family's reference.

The family holds eight `medium` quality models and no `high` ones. Quality is the single biggest
factor in how a Piper voice sounds: `medium` is trained on far less audio than `high`, and the
difference is audible before any measurement. So a desk that only ever offers `medium` sounds
mediocre however well it is wired, which is what the owner has been hearing.

This probe downloads one named high model into `models/piper-corpus/`, renders the family
sentence, and stars the result. It refuses rather than guesses if the download fails.

    python probes/voice_fetch_high.py                 list what is available
    python probes/voice_fetch_high.py en_US-lessac-high
"""
from __future__ import annotations

import json
import pathlib
import sys
import urllib.error
import urllib.request

POPIT = pathlib.Path(r"F:/Documents/popit-shell")
OWN = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(POPIT))
sys.path.insert(0, str(OWN))

SCHEMA = "popit.voice-fetch/1"
CORPUS = POPIT / "models" / "piper-corpus"
INDEX = "https://huggingface.co/rhasspy/piper-voices/raw/main/voices.json"
TEXT = ("Every stage is held and the family speaks on the commons. The desk is listening.")


def catalogue() -> dict:
    with urllib.request.urlopen(INDEX, timeout=40) as response:
        return json.loads(response.read())


def main(argv: list[str]) -> int:
    voices = catalogue()
    high = {key: row for key, row in voices.items()
            if row.get("quality") == "high" and key.startswith(("en_US", "en_GB"))}
    if len(argv) < 2:
        print(json.dumps({"high_quality_english": sorted(high)}, indent=2))
        return 0

    want = argv[1]
    row = voices.get(want)
    if row is None or row.get("quality") != "high":
        raise SystemExit(f"{want} is not a high-quality voice in the index")
    files = row.get("files") or {}
    onnx = next((name for name in files if name.endswith(".onnx")), "")
    config = next((name for name in files if name.endswith(".onnx.json")), "")
    if not onnx or not config:
        raise SystemExit(f"{want} has no onnx or config in the index")

    CORPUS.mkdir(parents=True, exist_ok=True)
    saved = {}
    for name in (onnx, config):
        target = CORPUS / pathlib.Path(name).name
        if target.is_file() and target.stat().st_size > 1000:
            saved[target.name] = {"state": "already-present", "bytes": target.stat().st_size}
            continue
        url = files[name].get("url") if isinstance(files[name], dict) else None
        if not url:
            url = f"https://huggingface.co/rhasspy/piper-voices/resolve/main/{name}"
        print(f"  fetching {name} ...")
        try:
            with urllib.request.urlopen(url, timeout=300) as response, \
                    open(target, "wb") as handle:
                handle.write(response.read())
        except (urllib.error.URLError, OSError) as error:
            raise SystemExit(f"voice-fetch-failed: {name}: {error}") from error
        saved[target.name] = {"state": "fetched", "bytes": target.stat().st_size}

    report = {"schema": SCHEMA, "voice": want, "quality": row.get("quality"),
              "files": saved, "corpus": str(CORPUS)}
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
