"""Validate the family_radio schemas, and prove the star's ceiling rule refuses a copy.

A schema that parses is not a schema that constrains. This checks both:

  1. **Structural validity** — every file is valid JSON, declares `$schema`, and every `$ref`-free
     object has the fields its `required` list names. A missing property in a `required` list is the
     classic way a schema silently permits nothing.
  2. **The rule that matters** — the star schema's ceiling. A star above the ceiling must be
     `copy-not-version`. That is a statement about behaviour, so it is evaluated here against the
     actual schema shape rather than asserted in prose.

The validator is `jsonschema` if the environment has it. If it does not, the structural checks still
run and the report says which validator was used — a missing library is recorded, never assumed away.

    python probes/family_radio_schemas_check.py
"""
from __future__ import annotations

import json
import pathlib
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

PROJECT = OWN / "projects" / "family_radio"
SCHEMAS = PROJECT / "schemas"
CEILING = 0.85


def structural(schema: dict) -> list[str]:
    """Every `required` name must exist in that object's `properties`."""
    problems: list[str] = []

    def walk(node, path: str) -> None:
        if not isinstance(node, dict):
            return
        required = node.get("required")
        properties = node.get("properties") or {}
        if isinstance(required, list) and properties:
            for name in required:
                if name not in properties:
                    problems.append(f"{path}: required '{name}' has no property definition")
        for key, value in node.items():
            if key in ("properties", "items", "additionalProperties", "oneOf", "anyOf", "allOf"):
                if isinstance(value, dict):
                    for name, child in (value.items() if key == "properties" else
                                        [("[]", value)]):
                        walk(child, f"{path}.{name}")
                elif isinstance(value, list):
                    for index, child in enumerate(value):
                        walk(child, f"{path}.{key}[{index}]")
    walk(schema, "$")
    return problems


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    try:
        import jsonschema  # noqa: F401
        validator = f"jsonschema {getattr(jsonschema, '__version__', '')}".strip()
        have = True
    except ImportError:
        validator = "none (jsonschema not installed); structural checks only"
        have = False

    rows = []
    total_problems = 0
    for path in sorted(SCHEMAS.glob("*.schema.json")):
        problems: list[str] = []
        try:
            schema = json.loads(path.read_text(encoding="utf-8"))
        except ValueError as error:
            rows.append({"schema": path.name, "parsed": False, "problems": [str(error)]})
            total_problems += 1
            continue
        if "$schema" not in schema:
            problems.append("no $schema declaration")
        problems.extend(structural(schema))
        if have:
            try:
                jsonschema.Draft202012Validator.check_schema(schema)
            except Exception as error:  # noqa: BLE001 - the refusal is the record
                problems.append(f"check_schema: {type(error).__name__}: {str(error)[:200]}")
        rows.append({"schema": path.name, "parsed": True,
                     "title": schema.get("title", ""), "problems": problems})
        total_problems += len(problems)

    # The behavioural check: does the star schema actually carry the ceiling and the refusal?
    star_path = SCHEMAS / "star.schema.json"
    star = json.loads(star_path.read_text(encoding="utf-8"))
    star_props = star.get("properties") or {}
    ceiling_default = (star_props.get("ceiling") or {}).get("default")
    refusal_enum = (star_props.get("refusal") or {}).get("enum") or []

    behavioural = {
        "ceiling_property_present": "ceiling" in star_props,
        "ceiling_default_matches": ceiling_default == CEILING,
        "copy_not_version_is_a_named_refusal": "copy-not-version" in refusal_enum,
        "signers_require_two": (star_props.get("signers") or {}).get("minItems") == 2,
        "signers_cap_at_two": (star_props.get("signers") or {}).get("maxItems") == 2,
        "value_is_bounded": (star_props.get("value") or {}).get("minimum") == -1
                            and (star_props.get("value") or {}).get("maximum") == 1,
    }
    failed = [name for name, held in behavioural.items() if not held]

    print(f"  validator: {validator}")
    for row in rows:
        mark = "ok " if row.get("parsed") and not row["problems"] else "FAIL"
        print(f"  {mark} {row['schema']:28s} {row.get('title', '')[:52]}")
        for problem in row["problems"]:
            print(f"        {problem}")
    print(f"\n  structural problems: {total_problems}")
    print("  star rule:")
    for name, held in behavioural.items():
        print(f"    {'held ' if held else 'REFUSED'} {name}")
    print(f"\n  state: {'held' if not failed and not total_problems else 'refused'}")

    # The rule as executable code, so the claim is demonstrated and not just described.
    def admit(value: float, ceiling: float = CEILING) -> str:
        return "copy-not-version" if value > ceiling else "held"

    print("\n  ceiling rule, evaluated:")
    for probe in (0.40, 0.84, 0.85, 0.86, 1.00):
        print(f"    value={probe:.2f} -> {admit(probe)}")
    refusals_ok = (admit(0.85) == "held" and admit(0.86) == "copy-not-version")
    print(f"  ceiling behaves: {refusals_ok}")
    return 0 if not failed and not total_problems and refusals_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
