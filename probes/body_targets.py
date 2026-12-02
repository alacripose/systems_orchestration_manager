"""Show the targets a body would press, and whether the chosen one is worth pressing.

The body presses the first invokable element from the last tree walk. That was leaving it on
`element_index 0`, which is the **Window** role: invoking a window is a no-op, so the press
"worked" while nothing happened. The driver reports `effect: unverifiable` for that, which is
honest but useless — the body was pressing a surface rather than a control.

This prints every invokable element with its role, so the choice can be judged: a button or a
link is a control, a Window or a Group is a container.

    python probes/body_targets.py
"""
from __future__ import annotations

import json
import pathlib

FRAME = pathlib.Path(r"F:/Documents/popit-shell/runlogs/toast/bodies/lattice.input.json")
OWN = pathlib.Path(__file__).resolve().parent
# Roles that a press can actually do something with. A Window, Group, Document or Pane is a
# container: it can expose the Invoke pattern and still do nothing when invoked.
CONTROLS = {"button", "pushbutton", "link", "hyperlink", "menuitem", "tabitem", "checkbox",
            "radiobutton", "combobox", "edit", "listitem"}


def main() -> int:
    frame = json.loads(FRAME.read_text(encoding="utf-8"))
    sight = frame.get("sight") or {}
    invokable = sight.get("invokable") or []
    rows = []
    for entry in invokable:
        role = str(entry.get("role") or "").lower()
        rows.append({**entry, "control": role in CONTROLS})
    controls = [row for row in rows if row["control"]]
    first = rows[0] if rows else {}
    report = {"schema": "popit.body-targets/1", "count": len(rows),
              "controls": len(controls), "first": first,
              "first_is_control": bool(first.get("control")),
              "rows": rows,
              "note": ("the body pressed `first`; a container is not a control")}
    out = OWN / "body-targets.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"  {'idx':>4} {'role':14s} {'control':7s} name")
    for row in rows:
        print(f"  {str(row.get('index')):>4} {str(row.get('role'))[:14]:14s} "
              f"{str(row['control']):7s} {str(row.get('name'))[:40]}")
    print(f"\n  invokable={len(rows)} controls={len(controls)} "
          f"first_is_control={report['first_is_control']}")
    print(f"  receipt: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
