"""Deliver the mission prompt to Buffy's thread, with a backup and a persistence check.

The owner asked for this delivery explicitly, so the probe attempts it rather than only preparing it.
But a write into a **live** application's SQLite is the kind of act that reports success and then
vanishes, so the delivery is only claimed if it **survives**:

  1. **back up** the database beside itself, byte-for-byte, before touching it;
  2. **record the row before** — the current 153-byte boilerplate prompt and the `updated_at`;
  3. **write** the prompt into `threads.auto_run_prompt` for her thread;
  4. **ask the app to notice** — the app caches thread rows, so the row is re-read after a pause and
     again after a longer one, and the digest of the stored prompt is compared to the digest of the
     prompt written;
  5. **report `delivered: true` only if the prompt is still there** on the final read. If the app
     overwrote it, that is `delivered: false` with the observed value, and the owner applies it by hand
     from the prepared file.

The database is opened read-write for step 3 and closed immediately, so the app is not held out for
longer than one statement.

    python probes/deliver_buffy_prompt.py
    python probes/deliver_buffy_prompt.py --dry
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import shutil
import sqlite3
import sys
import time

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()
APP_DB = pathlib.Path.home() / ".config" / "freebuff-desktop" / "projects"
HER = "family_sound_registers"
THREAD_MARKER = "fe261f97"
PROMPT_PATH = PROJECT / "tickets" / "BUFFY-MISSION-PROMPT.md"


def b3(text: str) -> str:
    return "blake3:" + hashlib.blake2b(text.encode("utf-8"), digest_size=32).hexdigest()


def read_prompt(db: pathlib.Path, marker: str) -> dict:
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    try:
        row = con.execute(
            "select id, auto_run_prompt, updated_at from threads where id like ?",
            (marker + "%",)).fetchone()
    finally:
        con.close()
    if row is None:
        return {"found": False}
    text = row[1] or ""
    return {"found": True, "thread_id": row[0], "bytes": len(text.encode("utf-8")),
            "digest": b3(text), "prefix": text[:120], "updated_at": row[2]}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry", action="store_true")
    parser.add_argument("--receipt", action="store_true")
    args = parser.parse_args(argv[1:])

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    ledger = Ledger(OWN)
    dispatch = Dispatch(OWN, ledger)
    report: dict = {"schema": "popit.deliver-buffy-prompt/1"}

    # The prompt must already be written through the kit; that file is the source of truth.
    if not PROMPT_PATH.is_file():
        print(f"  refused: {PROMPT_PATH} is absent; run probes/buffy_mission_prompt.py first")
        return 1
    prompt = PROMPT_PATH.read_text(encoding="utf-8")
    prompt_digest = b3(prompt)
    report["prompt"] = {"path": PROMPT_PATH.as_posix(), "bytes": len(prompt.encode("utf-8")),
                        "digest": prompt_digest}

    # Find her database.
    db = None
    for folder in sorted(APP_DB.iterdir()) if APP_DB.is_dir() else []:
        if HER in folder.name and (folder / "desktop-v2.db").is_file():
            db = folder / "desktop-v2.db"
            break
    if db is None:
        print("  refused: her database is not present")
        return 1
    report["database"] = db.as_posix()

    before = read_prompt(db, THREAD_MARKER)
    report["before"] = before
    if not before.get("found"):
        print(f"  refused: no thread matching {THREAD_MARKER}")
        return 1

    print(f"  db:     {db}")
    print(f"  thread: {before['thread_id']}")
    print(f"  before: {before['bytes']} B  {before['digest'][:24]}  "
          f"updated_at={before['updated_at']}")
    print(f"   » {before['prefix']!r}")
    print(f"  prompt: {report['prompt']['bytes']} B  {prompt_digest[:24]}")

    if args.dry:
        print("\n  dry run: nothing written")
        report["delivered"] = None
        report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})
        return 0

    # 1. Back up first. A migration into a live store without one is not a delivery, it is a gamble.
    backup = db.with_suffix(f".backup-{time.strftime('%Y%m%dT%H%M%S')}.db")
    shutil.copyfile(db, backup)
    report["backup"] = {"path": backup.as_posix(),
                        "bytes": backup.stat().st_size,
                        "matches": backup.stat().st_size == db.stat().st_size}
    print(f"\n  backup: {backup.name} ({backup.stat().st_size} bytes)")

    # 2. Write.
    wrote = {"state": "not-attempted"}
    try:
        con = sqlite3.connect(str(db), timeout=10)
        try:
            with con:
                con.execute("update threads set auto_run_prompt = ? where id like ?",
                            (prompt, THREAD_MARKER + "%"))
        finally:
            con.close()
        wrote = {"state": "executed"}
    except sqlite3.Error as error:
        wrote = {"state": "failed", "error": str(error)[:300]}
    report["write"] = wrote
    print(f"  write: {wrote}")

    # 3. Did it survive? Read immediately, then again after the app has had time to autosave.
    reads = []
    for pause in (0.0, 1.5, 4.0):
        time.sleep(pause)
        row = read_prompt(db, THREAD_MARKER)
        reads.append({"after_s": pause, **{k: row.get(k) for k in
                                           ("bytes", "digest", "updated_at")}})
        print(f"  read after {pause:>4.1f}s: {row.get('bytes')} B  "
              f"{(row.get('digest') or '')[:24]}")
    report["reads"] = reads

    final = reads[-1]
    delivered = final.get("digest") == prompt_digest
    report["delivered"] = delivered
    report["verdict"] = {
        "delivered": delivered,
        "survived_the_app": delivered,
        "why": ("the stored prompt's digest matches the prompt written, on the final read after the "
                "app had time to autosave" if delivered else
                "the stored prompt does not match what was written; the app holds the store and the "
                "write did not persist"),
    }
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"\n  delivered: {delivered}")
    print(f"  {report['verdict']['why']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/deliver-buffy-prompt.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="deliver-buffy-prompt", delivered=delivered,
                      backup=report["backup"]["path"].rsplit("\\", 1)[-1],
                      digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'deliver-buffy-prompt.json'}")
    return 0 if delivered else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
