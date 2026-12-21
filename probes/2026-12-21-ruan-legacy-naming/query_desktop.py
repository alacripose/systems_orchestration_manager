import json
import sqlite3
import sys

ROOT = "/mnt/f/Documents/systems_orchestration_manager/probes/build/archive"
STORES = {
    "office": ROOT + "/systems_orchestration_manager-1bae7714-51d7-45b4-bfad-82fa64cf6646/desktop-v2.db",
    "civrestore": ROOT + "/civilian-restore-b95c19d1-6a40-4a58-aa97-b13aa0a5486d/desktop-v2.db",
}
TARGETS = [
    "e41589db-34eb-4f54-99a4-89c8472d7037",
    "b81245ed-7f48-4f61-9eb7-00bd958b11b1",
]
out = {}
for label, path in STORES.items():
    con = sqlite3.connect(path)
    con.row_factory = sqlite3.Row
    entry = {"path": path}
    tables = [r[0] for r in con.execute("select name from sqlite_master where type='table' order by name")]
    entry["tables"] = {t: con.execute("select count(*) from " + t).fetchone()[0] for t in tables}
    entry["thread_columns"] = [r[1] for r in con.execute("pragma table_info(threads)")]
    entry["messages_columns"] = [r[1] for r in con.execute("pragma table_info(messages)")]
    range_sql = "select id, title, project_path, created_at, updated_at from threads where id >= '71e8f398' AND id < '71e8f399'"
    entry["range_sql"] = range_sql
    entry["range_plan"] = [dict(r) for r in con.execute("explain query plan " + range_sql)]
    entry["range_rows"] = [dict(r) for r in con.execute(range_sql)]
    entry["range_count"] = con.execute("select count(*) from threads where id >= '71e8f398' AND id < '71e8f399'").fetchone()[0]
    eq_sql = "select id, title, project_path, created_at, updated_at from threads where id = '71e8f398-7e26-4dd1-b562-3f79fc44e359'"
    entry["eq_sql"] = eq_sql
    entry["eq_plan"] = [dict(r) for r in con.execute("explain query plan " + eq_sql)]
    entry["eq_rows"] = [dict(r) for r in con.execute(eq_sql)]
    entry["targets"] = {}
    for tid in TARGETS:
        row = con.execute("select * from threads where id = ?", (tid,)).fetchone()
        d = dict(row) if row else None
        if d is not None:
            for key, value in list(d.items()):
                if isinstance(value, str) and len(value) > 400:
                    d[key] = value[:400] + "...[truncated]"
        msg_count = con.execute("select count(*) from messages where thread_id = ?", (tid,)).fetchone()[0]
        entry["targets"][tid] = {"row": d, "messages": msg_count}
    entry["all_ids"] = [r[0] for r in con.execute("select id from threads order by id")]
    entry["fts_data"] = []
    try:
        for r in con.execute("select * from freebuff_conversation_search_data"):
            row = {}
            for k in r.keys():
                v = r[k]
                if isinstance(v, bytes):
                    v = v.hex()[:200]
                elif isinstance(v, str) and len(v) > 400:
                    v = v[:400] + "...[truncated]"
                row[k] = v
            entry["fts_data"].append(row)
    except Exception as exc:
        entry["fts_error"] = str(exc)
    out[label] = entry
    con.close()
print(json.dumps(out, indent=2, ensure_ascii=False))
