"""Give Lattice a dual-signed identity on the family gateway, and take presence through it.

Two distinct signers are required: one signature is `signature-absent`, one key used twice is
`signature-not-dual`. Key generation, trust enrolment and the probe all go through the
project's own `envelope.py`, `tools/cua_gateway.py` and `tools/presence_vector.py`. This
script only drives them.

    enroll   create two keys and enrol both public halves in the gateway trust registry
    probe    send one dual-signed presence probe and record the presence decision
    show     recompute presence visibility without sending a probe
"""
from __future__ import annotations

import json
import pathlib
import sys

ROOT = pathlib.Path(r"F:/Documents/popit-shell")
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

import cua_gateway  # noqa: E402
import envelope  # noqa: E402
import presence_vector  # noqa: E402

KEYS = ROOT / "runlogs" / "presence" / "keys"
PORT = 8791


def keypair(name: str) -> tuple[pathlib.Path, pathlib.Path]:
    KEYS.mkdir(parents=True, exist_ok=True)
    private = KEYS / f"{name}.pem"
    public = KEYS / f"{name}.pub.pem"
    if not private.is_file() or not public.is_file():
        envelope.keygen(private, public)
    return private, public


def pairs() -> list[tuple[pathlib.Path, pathlib.Path]]:
    """Two distinct private keys with their matching public keys."""
    return [keypair("lattice-1"), keypair("lattice-2")]


def enroll() -> int:
    rows = []
    for index, (private, public) in enumerate(pairs(), 1):
        rows.append(cua_gateway.trust_key(public.read_text(encoding="utf-8"),
                                          f"lattice-{index}"))
    print(json.dumps({
        "signers": [{"private": str(private), "public": str(public)}
                    for private, public in pairs()],
        "fingerprints": [row.get("fingerprint") for row in rows],
        "trust_path": str(cua_gateway.paths()["trust"]),
    }, indent=2))
    return 0


def main(argv: list[str]) -> int:
    command = argv[1] if len(argv) > 1 else "show"
    if command == "enroll":
        return enroll()
    if command == "probe":
        result = cua_gateway.probe(PORT, [(str(private), str(public))
                                          for private, public in pairs()])
        print("gateway:", json.dumps(result, ensure_ascii=False)[:600])
        record = presence_vector.record(result)
        print("presence:", json.dumps(record, indent=2, ensure_ascii=False))
        return 0
    print(json.dumps(presence_vector.show(), indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
