"""Hash-pinned ids for the enclave and Goose format families.

A current id is `family/<32 lowercase hex>` computed from the family contract. A numeric suffix is
a legacy counter and is read as a migration input; an id from another family, or a different hash
in this family, is refused. This is the same rule as openlock's `FormatId`/`FormatFamily`.
"""
from __future__ import annotations

import hashlib
import re


def derive_id(family: str, preimage: str) -> str:
    """The one shared derivation: SHA-256 first 16 bytes, lowercase, under the family."""
    digest = hashlib.sha256(preimage.encode("utf-8")).hexdigest()
    return f"{family}/{digest[:32]}"


def contract(family: str, legacy: int = 1) -> str:
    return (f"family\t{family}\n"
            f"legacy-family\t{family}\n"
            f"legacy-schema\t{legacy}\n"
            f"reader\t{family}.reader.v1\n")


CONTRACTS = {
    "dl-enclave.pkg": (
        "family\tdl-enclave.pkg\n"
        "legacy-family\tdl-enclave.pkg\n"
        "legacy-schema\t1\n"
        "reader\tdl-enclave.pkg.reader.v1\n"
        "field\tpackage\nfield\tbuilt-by\nfield\tpayload\n"
        "field\tmodule\nfield\tformat\nfield\taxes\nfield\trequires\nfield\trecord-id\n"
        "refusal\tmagic\nrefusal\tframe-version\nrefusal\tflags\n"
        "refusal\theader-oversize\nrefusal\theader-key\nrefusal\tmodule-kind\n"
        "refusal\tmodule-path\nrefusal\tpayload-digest\nrefusal\ttrailer-digest\n"
        "refusal\tlength\n"
    ),
    "dl-enclave.sig": contract("dl-enclave.sig"),
    "goose.mod": (
        "family\tgoose.mod\n"
        "legacy-family\tgoose.mod\n"
        "legacy-schema\t1\n"
        "reader\tgoose.mod.reader.v1\n"
        "field\tmod\nfield\tsource\nfield\tjava\nfield\tentrypoint\n"
        "field\trequires\nfield\tcontent\nfield\tformat\n"
    ),
    "goose.vanilla": contract("goose.vanilla"),
    "goose.client": contract("goose.client"),
    "goose.java": contract("goose.java"),
    "goose.native": contract("goose.native"),
    "goose.modset": contract("goose.modset"),
    "goose.deadlock": contract("goose.deadlock"),
    "goose.deadlock.map": contract("goose.deadlock.map"),
    "goose.source2": contract("goose.source2"),
    "goose.clouds": contract("goose.clouds"),
    "goose.materials": contract("goose.materials"),
}

FORMATS = {
    family: derive_id(family, preimage).rsplit("/", 1)[1]
    for family, preimage in CONTRACTS.items()
}

_LEGACY = re.compile(r"^([a-z0-9][a-z0-9.-]*)/([0-9]+)$")
_HASH = re.compile(r"^([a-z0-9][a-z0-9.-]*)/([0-9a-f]{32})$")


def current(family: str) -> str:
    return f"{family}/{FORMATS[family]}"


def same_family(declared: str, family: str) -> bool:
    prefix, _, _ = declared.rpartition("/")
    return prefix == family


def is_legacy(declared: str, family: str) -> bool:
    match = _LEGACY.match(declared)
    if not match or match.group(1) != family:
        return False
    suffix = match.group(2)
    # A 32-character hex-shaped suffix is a hash, even when it is all digits.
    return not (len(suffix) == 32 and all(ch in "0123456789abcdef" for ch in suffix))


def upgrade(declared: str, family: str) -> tuple[str, bool]:
    """Return (current id, upgraded?). A foreign family or hash is refused by ValueError."""
    target = current(family)
    if declared == target:
        return target, False
    if not same_family(declared, family):
        raise ValueError(f"format-hash-mismatch: {declared}; this family is {target}")
    if is_legacy(declared, family):
        return target, True
    raise ValueError(f"format-hash-mismatch: {declared}; this family is {target}")
